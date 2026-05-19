import json
import uuid
from datetime import datetime

from fastapi import APIRouter, Depends, Query, UploadFile, File, HTTPException, WebSocket, WebSocketDisconnect, Body
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from common_pkg.database.session import get_db
from common_pkg.security.rbac import get_current_user, optional_current_user

from app.config import settings
from app.models.media import MediaFile, VideoVariant, MediaStatus
from app.models.upload import UploadSession
from app.models.live import LiveStream, LiveClip
from app.models.moderation import ModerationQueueItem, ModerationResult

from app.services.upload_service import (
    start_upload_session, process_upload_chunk, complete_upload,
    get_upload_status, cancel_upload, pause_upload, resume_upload,
)
from app.services.transcoding_service import transcode_media, update_media_with_transcode_result
from app.services.live_stream_service import (
    create_stream, start_stream, end_stream, create_clip,
    get_stream_analytics, get_active_streams,
)
from app.services.moderation_service import auto_moderate, get_moderation_queue, review_moderation_item
from app.services.storage_service import storage_service
from app.websocket.live_ws import handle_live_ws

router = APIRouter(prefix="/api/v1/media", tags=["media"])


# ─── Upload ───

@router.post("/upload/start")
async def upload_start(
    body: dict = Body(...),
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    user_id = current_user.get("sub")
    session = await start_upload_session(
        db=db,
        user_id=user_id,
        file_name=body["file_name"],
        file_size=body["file_size"],
        mime_type=body["mime_type"],
        media_type=body.get("media_type", "video"),
        total_chunks=body["total_chunks"],
        metadata=body.get("metadata"),
    )
    return {
        "session_id": str(session.id),
        "media_id": str(session.id),
        "chunk_size": settings.CHUNK_SIZE,
        "total_chunks": session.total_chunks,
    }


@router.post("/upload/chunk")
async def upload_chunk(
    session_id: str = Query(...),
    chunk_index: int = Query(...),
    chunk: UploadFile = File(...),
    checksum: str | None = Query(None),
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    chunk_data = await chunk.read()
    result = await process_upload_chunk(db, session_id, chunk_index, chunk_data, checksum)
    return result


@router.post("/upload/complete")
async def upload_complete(
    body: dict = Body(...),
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    media = await complete_upload(
        db=db,
        session_id=body["session_id"],
        title=body.get("title"),
        description=body.get("description"),
    )
    return {
        "media_id": str(media.id),
        "status": media.status,
        "url": media.original_url,
    }


@router.get("/upload/status/{session_id}")
async def upload_status(
    session_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return await get_upload_status(db, session_id)


@router.delete("/upload/cancel/{session_id}")
async def upload_cancel(
    session_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    await cancel_upload(db, session_id)
    return {"status": "cancelled"}


@router.post("/upload/pause/{session_id}")
async def upload_pause(
    session_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    await pause_upload(db, session_id)
    return {"status": "paused"}


@router.post("/upload/resume/{session_id}")
async def upload_resume(
    session_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    await resume_upload(db, session_id)
    return {"status": "resumed"}


# ─── Media CRUD ───

@router.get("/{media_id}")
async def get_media(
    media_id: str,
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(MediaFile).where(MediaFile.id == media_id, MediaFile.status != MediaStatus.DELETED.value)
    )
    record = result.scalar_one_or_none()
    if not record:
        raise HTTPException(status_code=404, detail="Media not found")
    return {c.name: getattr(record, c.name) for c in MediaFile.__table__.columns}


@router.get("/{media_id}/stream")
async def stream_media(
    media_id: str,
    resolution: str = Query("720p", regex="^(1080p|720p|480p|360p)$"),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(MediaFile).where(MediaFile.id == media_id))
    media = result.scalar_one_or_none()
    if not media:
        raise HTTPException(status_code=404, detail="Media not found")

    if media.master_playlist_key:
        return {
            "media_id": media_id,
            "type": "hls",
            "master_playlist": f"{settings.CDN_URL}/{media.master_playlist_key}",
            "playlist": f"{settings.CDN_URL}/{media.hls_playlist_key}/{resolution}/index.m3u8",
        }

    variant_result = await db.execute(
        select(VideoVariant).where(
            VideoVariant.media_id == media_id,
            VideoVariant.variant_type == resolution,
            VideoVariant.status == "ready",
        )
    )
    variant = variant_result.scalar_one_or_none()
    if variant:
        return {"media_id": media_id, "type": "hls", "url": variant.url}

    raise HTTPException(status_code=404, detail=f"No {resolution} stream available")


@router.get("/{media_id}/thumbnail")
async def thumbnail(
    media_id: str,
    size: str = Query("medium", regex="^(small|medium|large)$"),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(MediaFile).where(MediaFile.id == media_id))
    media = result.scalar_one_or_none()
    if not media or not media.thumbnail_key:
        raise HTTPException(status_code=404, detail="Thumbnail not found")
    return {"url": f"{settings.CDN_URL}/{media.thumbnail_key}"}


@router.delete("/{media_id}")
async def delete_media(
    media_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    result = await db.execute(select(MediaFile).where(MediaFile.id == media_id))
    media = result.scalar_one_or_none()
    if not media:
        raise HTTPException(status_code=404, detail="Media not found")

    await storage_service.delete_file(media.storage_key)
    if media.thumbnail_key:
        await storage_service.delete_file(media.thumbnail_key)
    if media.master_playlist_key:
        await storage_service.delete_file(media.master_playlist_key)

    variant_result = await db.execute(select(VideoVariant).where(VideoVariant.media_id == media_id))
    for v in variant_result.scalars().all():
        await storage_service.delete_file(v.storage_key)
        await db.delete(v)

    media.status = MediaStatus.DELETED.value
    await db.flush()
    return {"status": "deleted"}


@router.get("/")
async def list_media(
    user_id: str | None = Query(None),
    media_type: str | None = Query(None),
    status: str | None = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    query = select(MediaFile).where(MediaFile.status != MediaStatus.DELETED.value)
    if user_id:
        query = query.where(MediaFile.user_id == user_id)
    if media_type:
        query = query.where(MediaFile.media_type == media_type)
    if status:
        query = query.where(MediaFile.status == status)
    query = query.order_by(MediaFile.created_at.desc())
    query = query.offset((page - 1) * page_size).limit(page_size)

    result = await db.execute(query)
    items = result.scalars().all()

    count_result = await db.execute(select(MediaFile.id).where(MediaFile.status != MediaStatus.DELETED.value))
    total = len(count_result.scalars().all())

    return {
        "items": [{c.name: getattr(m, c.name) for c in MediaFile.__table__.columns} for m in items],
        "total": total,
        "page": page,
        "page_size": page_size,
    }


# ─── Transcoding ───

@router.post("/{media_id}/transcode")
async def transcode_media_endpoint(
    media_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    result = await db.execute(select(MediaFile).where(MediaFile.id == media_id))
    media = result.scalar_one_or_none()
    if not media:
        raise HTTPException(status_code=404, detail="Media not found")

    from app.workers.transcode_worker import transcode_video
    transcode_video.delay(media_id)
    return {"status": "queued", "media_id": media_id}


@router.get("/{media_id}/transcode-status")
async def transcode_status(
    media_id: str,
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(MediaFile).where(MediaFile.id == media_id))
    media = result.scalar_one_or_none()
    if not media:
        raise HTTPException(status_code=404, detail="Media not found")

    variant_result = await db.execute(
        select(VideoVariant).where(VideoVariant.media_id == media_id)
    )
    variants = [
        {
            "type": v.variant_type,
            "status": v.status,
            "width": v.width,
            "height": v.height,
            "bitrate": v.bitrate,
            "url": v.url,
        }
        for v in variant_result.scalars().all()
    ]

    return {
        "media_id": media_id,
        "status": media.status,
        "progress": media.processing_progress,
        "variants": variants,
        "thumbnail": f"{settings.CDN_URL}/{media.thumbnail_key}" if media.thumbnail_key else None,
        "hls": f"{settings.CDN_URL}/{media.master_playlist_key}" if media.master_playlist_key else None,
    }


# ─── Live Stream ───

@router.post("/stream/start")
async def stream_start(
    body: dict = Body(...),
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    user_id = current_user.get("sub")
    stream = await create_stream(
        db=db,
        user_id=user_id,
        title=body["title"],
        description=body.get("description"),
        category=body.get("category"),
        tags=body.get("tags"),
        dvr_enabled=body.get("dvr_enabled", True),
    )
    return {
        "stream_id": str(stream.id),
        "stream_key": stream.stream_key,
        "rtmp_url": stream.rtmp_url,
        "hls_url": stream.hls_url,
        "playback_url": stream.playback_url,
    }


@router.post("/stream/end")
async def stream_end(
    body: dict = Body(...),
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    stream = await end_stream(db, body["stream_id"])
    return {
        "stream_id": str(stream.id),
        "status": stream.status,
        "duration": (stream.ended_at - stream.started_at).total_seconds() if stream.started_at and stream.ended_at else 0,
        "peak_viewers": stream.peak_viewers,
    }


@router.get("/stream/key")
async def get_stream_key(
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    user_id = current_user.get("sub")
    result = await db.execute(
        select(LiveStream).where(
            LiveStream.user_id == user_id,
            LiveStream.status.in_(["idle", "live"]),
        ).order_by(LiveStream.created_at.desc()).limit(1)
    )
    stream = result.scalar_one_or_none()
    if not stream:
        return {"has_key": False}
    return {
        "has_key": True,
        "stream_id": str(stream.id),
        "stream_key": stream.stream_key,
        "rtmp_url": stream.rtmp_url,
        "status": stream.status,
    }


@router.get("/stream/analytics/{stream_id}")
async def stream_analytics(
    stream_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return await get_stream_analytics(db, stream_id)


@router.get("/stream/replay/{stream_id}")
async def stream_replay(
    stream_id: str,
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(LiveStream).where(LiveStream.id == stream_id))
    stream = result.scalar_one_or_none()
    if not stream:
        raise HTTPException(status_code=404, detail="Stream not found")

    clip_result = await db.execute(
        select(LiveClip).where(
            LiveClip.stream_id == stream_id,
            LiveClip.status == "ready",
        ).order_by(LiveClip.created_at.desc())
    )
    clips = [
        {
            "id": str(c.id),
            "title": c.title,
            "duration": c.duration,
            "storage_key": c.storage_key,
        }
        for c in clip_result.scalars().all()
    ]

    return {
        "stream_id": stream_id,
        "title": stream.title,
        "hls_url": stream.hls_url,
        "recording": stream.recording_enabled,
        "clips": clips,
    }


@router.get("/stream/active")
async def active_streams(
    db: AsyncSession = Depends(get_db),
):
    streams = await get_active_streams(db)
    return [
        {
            "id": str(s.id),
            "title": s.title,
            "user_id": s.user_id,
            "viewer_count": s.viewer_count,
            "thumbnail": s.thumbnail_key,
            "category": s.category,
            "started_at": s.started_at.isoformat() if s.started_at else None,
        }
        for s in streams
    ]


@router.post("/stream/clip")
async def create_stream_clip(
    body: dict = Body(...),
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    user_id = current_user.get("sub")
    clip = await create_clip(
        db=db,
        stream_id=body["stream_id"],
        user_id=user_id,
        title=body["title"],
        start_time=body["start_time"],
        end_time=body["end_time"],
    )
    return {
        "clip_id": str(clip.id),
        "title": clip.title,
        "duration": clip.duration,
        "status": clip.status,
    }


# ─── Moderation ───

@router.post("/{media_id}/moderate")
async def moderate_media(
    media_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    result = await auto_moderate(db, media_id)
    return {
        "media_id": media_id,
        "is_flagged": result.is_flagged,
        "overall_score": result.overall_score,
        "flags": result.flags,
        "action": result.action,
    }


@router.get("/moderation/queue")
async def moderation_queue(
    status: str | None = Query(None),
    limit: int = Query(50, le=200),
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    items = await get_moderation_queue(db, status, limit)
    return [
        {
            "id": str(item.id),
            "media_id": item.media_id,
            "media_type": item.media_type,
            "reason": item.reason,
            "score": item.score,
            "status": item.status,
            "created_at": item.created_at.isoformat(),
        }
        for item in items
    ]


@router.post("/moderation/review/{item_id}")
async def moderation_review(
    item_id: str,
    body: dict = Body(...),
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    user_id = current_user.get("sub")
    item = await review_moderation_item(
        db=db,
        item_id=item_id,
        status=body["status"],
        reviewer_id=user_id,
        notes=body.get("notes"),
    )
    return {"status": item.status, "reviewed": True}


# ─── WebSocket ───

@router.websocket("/ws/live/{stream_id}")
async def live_websocket(
    websocket: WebSocket,
    stream_id: str,
    token: str | None = Query(None),
):
    user_id = None
    if token:
        try:
            from common_pkg.security.jwt import decode_access_token
            payload = decode_access_token(token)
            user_id = payload.get("sub")
        except Exception:
            pass
    await handle_live_ws(websocket, stream_id, user_id)


# ─── Upload via presigned URL ───

@router.post("/upload/generate-url")
async def generate_upload_url(
    body: dict = Body(...),
    current_user: dict = Depends(get_current_user),
):
    user_id = current_user.get("sub")
    content_type = body.get("content_type")
    file_name = body.get("file_name")
    file_size = body.get("file_size")

    if not all([content_type, file_name, file_size]):
        raise HTTPException(status_code=422, detail="content_type, file_name, and file_size are required")

    key = f"uploads/{user_id}/{uuid.uuid4()}/{file_name}"
    post_data = await storage_service.generate_presigned_post(key, content_type)

    return {
        "upload_url": post_data["url"],
        "fields": post_data["fields"],
        "key": key,
        "media_id": str(uuid.uuid4()),
    }
