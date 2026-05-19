import asyncio
import json
import os
import secrets
import string
import subprocess
import tempfile
from datetime import datetime

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.models.live import LiveStream, LiveClip, StreamEvent
from app.services.storage_service import storage_service


def generate_stream_key(length: int = 32) -> str:
    alphabet = string.ascii_letters + string.digits
    return "".join(secrets.choice(alphabet) for _ in range(length))


async def create_stream(
    db: AsyncSession,
    user_id: str,
    title: str,
    description: str | None = None,
    category: str | None = None,
    tags: list[str] | None = None,
    dvr_enabled: bool = True,
) -> LiveStream:
    stream_key = generate_stream_key()
    rtmp_url = f"rtmp://{settings.RTMP_HOST}:{settings.RTMP_PORT}/live/{stream_key}"
    hls_url = f"{settings.CDN_URL}/live/{stream_key}/index.m3u8"
    playback_url = f"{settings.CDN_URL}/live/{stream_key}/index.m3u8"

    stream = LiveStream(
        user_id=user_id,
        title=title,
        description=description,
        stream_key=stream_key,
        status="idle",
        rtmp_url=rtmp_url,
        hls_url=hls_url,
        playback_url=playback_url,
        dvr_enabled=dvr_enabled,
        dvr_duration=settings.LIVE_DVR_MAX,
        category=category,
        tags=tags or [],
        recording_enabled=True,
    )
    db.add(stream)
    await db.flush()

    hls_dir = os.path.join(settings.LIVE_HLS_DIR, stream_key)
    os.makedirs(hls_dir, exist_ok=True)

    return stream


async def start_stream(db: AsyncSession, stream_id: str) -> LiveStream:
    result = await db.execute(select(LiveStream).where(LiveStream.id == stream_id))
    stream = result.scalar_one_or_none()
    if not stream:
        raise ValueError("Stream not found")

    stream.status = "live"
    stream.started_at = datetime.utcnow()

    event = StreamEvent(
        stream_id=stream_id,
        event_type="stream_start",
        payload={"timestamp": datetime.utcnow().isoformat()},
    )
    db.add(event)
    await db.flush()

    return stream


async def end_stream(db: AsyncSession, stream_id: str) -> LiveStream:
    result = await db.execute(select(LiveStream).where(LiveStream.id == stream_id))
    stream = result.scalar_one_or_none()
    if not stream:
        raise ValueError("Stream not found")

    stream.status = "ended"
    stream.ended_at = datetime.utcnow()

    event = StreamEvent(
        stream_id=stream_id,
        event_type="stream_end",
        payload={
            "timestamp": datetime.utcnow().isoformat(),
            "duration": (stream.ended_at - stream.started_at).total_seconds() if stream.started_at else 0,
            "peak_viewers": stream.peak_viewers,
        },
    )
    db.add(event)
    await db.flush()

    if stream.recording_enabled:
        await archive_stream_recording(stream)

    return stream


async def archive_stream_recording(stream: LiveStream) -> str | None:
    hls_dir = os.path.join(settings.LIVE_HLS_DIR, stream.stream_key)
    if not os.path.exists(hls_dir):
        return None

    output_path = f"/tmp/replay_{stream.stream_key}.mp4"
    cmd = [
        "ffmpeg", "-y",
        "-i", os.path.join(hls_dir, "index.m3u8"),
        "-c", "copy",
        "-bsf:a", "aac_adtstoasc",
        output_path,
    ]
    proc = await asyncio.create_subprocess_exec(
        *cmd,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
    )
    await proc.communicate()

    if os.path.exists(output_path):
        replay_key = f"replays/{stream.stream_key}.mp4"
        await storage_service.upload_file(output_path, replay_key, "video/mp4")
        os.remove(output_path)
        return replay_key

    return None


async def create_clip(
    db: AsyncSession,
    stream_id: str,
    user_id: str,
    title: str,
    start_time: float,
    end_time: float,
) -> LiveClip:
    result = await db.execute(select(LiveStream).where(LiveStream.id == stream_id))
    stream = result.scalar_one_or_none()
    if not stream:
        raise ValueError("Stream not found")

    duration = end_time - start_time
    hls_dir = os.path.join(settings.LIVE_HLS_DIR, stream.stream_key)
    clip_key = f"clips/{stream.stream_key}/{uuid.uuid4()}.mp4"

    clip = LiveClip(
        stream_id=stream_id,
        user_id=user_id,
        title=title,
        start_time=start_time,
        end_time=end_time,
        duration=duration,
        status="processing",
    )
    db.add(clip)
    await db.flush()

    output_path = f"/tmp/clip_{clip.id}.mp4"
    cmd = [
        "ffmpeg", "-y",
        "-ss", str(start_time),
        "-i", os.path.join(hls_dir, "index.m3u8"),
        "-t", str(duration),
        "-c", "copy",
        output_path,
    ]
    proc = await asyncio.create_subprocess_exec(
        *cmd,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
    )
    await proc.communicate()

    if os.path.exists(output_path):
        await storage_service.upload_file(output_path, clip_key, "video/mp4")
        clip.storage_key = clip_key
        clip.status = "ready"
        os.remove(output_path)
    else:
        clip.status = "failed"

    await db.flush()
    return clip


async def update_viewer_count(
    db: AsyncSession,
    stream_id: str,
    viewer_count: int,
) -> None:
    result = await db.execute(select(LiveStream).where(LiveStream.id == stream_id))
    stream = result.scalar_one_or_none()
    if stream:
        stream.viewer_count = viewer_count
        if viewer_count > stream.peak_viewers:
            stream.peak_viewers = viewer_count
        await db.flush()


async def get_stream_analytics(db: AsyncSession, stream_id: str) -> dict:
    result = await db.execute(select(LiveStream).where(LiveStream.id == stream_id))
    stream = result.scalar_one_or_none()
    if not stream:
        raise ValueError("Stream not found")

    event_result = await db.execute(
        select(StreamEvent).where(StreamEvent.stream_id == stream_id)
    )
    events = event_result.scalars().all()

    clip_result = await db.execute(
        select(func.count(LiveClip.id)).where(LiveClip.stream_id == stream_id)
    )
    clip_count = clip_result.scalar()

    duration = 0
    if stream.started_at and stream.ended_at:
        duration = (stream.ended_at - stream.started_at).total_seconds()

    return {
        "stream_id": str(stream.id),
        "title": stream.title,
        "status": stream.status,
        "duration": duration,
        "peak_viewers": stream.peak_viewers,
        "avg_viewers": sum(e.payload.get("viewer_count", 0) for e in events if e.payload) / max(len(events), 1),
        "total_watch_time": stream.total_watch_time,
        "total_likes": stream.like_count,
        "clip_count": clip_count,
        "event_count": len(events),
    }


async def get_active_streams(db: AsyncSession) -> list[LiveStream]:
    result = await db.execute(
        select(LiveStream).where(LiveStream.status == "live").order_by(LiveStream.viewer_count.desc())
    )
    return list(result.scalars().all())


import uuid
