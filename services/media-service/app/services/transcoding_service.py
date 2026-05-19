import asyncio
import json
import os
import subprocess
import tempfile
from pathlib import Path
from typing import AsyncGenerator

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.models.media import MediaFile, VideoVariant, MediaStatus
from app.services.storage_service import storage_service

RESOLUTIONS = [
    {"name": "360p", "width": 640, "height": 360, "bitrate": "800k", "maxrate": "1000k"},
    {"name": "480p", "width": 854, "height": 480, "bitrate": "1500k", "maxrate": "2000k"},
    {"name": "720p", "width": 1280, "height": 720, "bitrate": "3000k", "maxrate": "4000k"},
    {"name": "1080p", "width": 1920, "height": 1080, "bitrate": "6000k", "maxrate": "8000k"},
]

AUDIO_BITRATES = {
    "360p": "96k",
    "480p": "128k",
    "720p": "192k",
    "1080p": "256k",
}


async def get_media_info(file_path: str) -> dict:
    cmd = [
        "ffprobe", "-v", "quiet",
        "-print_format", "json",
        "-show_format",
        "-show_streams",
        file_path,
    ]
    proc = await asyncio.create_subprocess_exec(
        *cmd,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
    )
    stdout, _ = await proc.communicate()
    return json.loads(stdout)


async def probe_remote_media(storage_key: str) -> dict:
    local_path = f"/tmp/probe_{os.path.basename(storage_key)}"
    await storage_service.download_file(storage_key, local_path)
    try:
        info = await get_media_info(local_path)
        return info
    finally:
        if os.path.exists(local_path):
            os.remove(local_path)


async def extract_metadata(file_path: str) -> dict:
    info = await get_media_info(file_path)
    format_info = info.get("format", {})
    video_stream = next(
        (s for s in info.get("streams", []) if s.get("codec_type") == "video"),
        {},
    )
    audio_stream = next(
        (s for s in info.get("streams", []) if s.get("codec_type") == "audio"),
        {},
    )

    return {
        "duration": float(format_info.get("duration", 0)),
        "size": int(format_info.get("size", 0)),
        "bitrate": int(format_info.get("bit_rate", 0)),
        "width": video_stream.get("width", 0),
        "height": video_stream.get("height", 0),
        "fps": eval(video_stream.get("avg_frame_rate", "0/1")) if "/" in video_stream.get("avg_frame_rate", "") else 0,
        "codec": video_stream.get("codec_name", ""),
        "audio_codec": audio_stream.get("codec_name", ""),
        "audio_bitrate": int(audio_stream.get("bit_rate", 0)),
        "has_audio": audio_stream.get("codec_type") == "audio",
    }


async def generate_thumbnail(
    file_path: str,
    output_path: str,
    at_seconds: float = 5.0,
    width: int = 1280,
) -> str:
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    cmd = [
        "ffmpeg", "-y",
        "-ss", str(at_seconds),
        "-i", file_path,
        "-vframes", "1",
        "-vf", f"scale={width}:-1",
        output_path,
    ]
    proc = await asyncio.create_subprocess_exec(
        *cmd,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
    )
    await proc.communicate()
    return output_path


async def generate_sprite_sheet(
    file_path: str,
    output_path: str,
    interval: float = 5.0,
    cols: int = 10,
) -> str:
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    cmd = [
        "ffmpeg", "-y",
        "-i", file_path,
        "-vf", f"fps=1/{interval},scale=160:90,tile={cols}x0",
        "-q:v", "2",
        output_path,
    ]
    proc = await asyncio.create_subprocess_exec(
        *cmd,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
    )
    await proc.communicate()
    return output_path


async def transcode_to_hls(
    file_path: str,
    output_dir: str,
    resolution: dict,
    index: int,
) -> dict:
    resolution_name = resolution["name"]
    variant_dir = os.path.join(output_dir, resolution_name)
    os.makedirs(variant_dir, exist_ok=True)

    playlist_path = os.path.join(variant_dir, "index.m3u8")
    segment_pattern = os.path.join(variant_dir, "segment_%03d.ts")

    scale = f"scale={resolution['width']}:{resolution['height']}:force_original_aspect_ratio=decrease,pad={resolution['width']}:{resolution['height']}:(ow-iw)/2:(oh-ih)/2"
    if resolution["height"] >= 720:
        scale = f"scale={resolution['width']}:{resolution['height']}:force_original_aspect_ratio=decrease"

    cmd = [
        "ffmpeg", "-y",
        "-i", file_path,
        "-vf", scale,
        "-c:v", "libx264",
        "-preset", "medium",
        "-b:v", resolution["bitrate"],
        "-maxrate", resolution["maxrate"],
        "-bufsize", str(int(resolution["bitrate"].replace("k", "")) * 2) + "k",
        "-c:a", "aac",
        "-b:a", AUDIO_BITRATES.get(resolution_name, "128k"),
        "-ar", "48000",
        "-ac", "2",
        "-f", "hls",
        "-hls_time", str(settings.HLS_SEGMENT_DURATION),
        "-hls_list_size", str(settings.HLS_PLAYLIST_SIZE),
        "-hls_flags", "independent_segments+delete_segments",
        "-hls_segment_filename", segment_pattern,
        "-progress", "pipe:1",
        "-loglevel", "warning",
        playlist_path,
    ]

    proc = await asyncio.create_subprocess_exec(
        *cmd,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
    )
    await proc.communicate()

    total_size = 0
    for f in Path(variant_dir).glob("*"):
        if f.is_file():
            total_size += f.stat().st_size

    return {
        "variant": resolution_name,
        "width": resolution["width"],
        "height": resolution["height"],
        "bitrate": resolution["bitrate"],
        "playlist_key": f"hls/{os.path.basename(output_dir)}/{resolution_name}/index.m3u8",
        "size": total_size,
    }


async def create_master_playlist(variants: list[dict], output_dir: str) -> str:
    master_path = os.path.join(output_dir, "master.m3u8")
    lines = ["#EXTM3U", "#EXT-X-VERSION:6"]
    for v in variants:
        bitrate_k = int(v["bitrate"].replace("k", "")) * 1000
        lines.append(
            f'#EXT-X-STREAM-INF:BANDWIDTH={bitrate_k},RESOLUTION={v["width"]}x{v["height"]},CODECS="avc1.4d001f,mp4a.40.2"'
        )
        lines.append(f"{v['variant']}/index.m3u8")

    with open(master_path, "w") as f:
        f.write("\n".join(lines))

    return "hls/" + os.path.basename(output_dir) + "/master.m3u8"


async def transcode_media(storage_key: str, media_id: str) -> dict:
    local_input = f"/tmp/transcode_{media_id}_{os.path.basename(storage_key)}"
    output_dir = f"/tmp/hls_{media_id}"

    try:
        await storage_service.download_file(storage_key, local_input)

        if not os.path.exists(local_input) or os.path.getsize(local_input) == 0:
            raise Exception("Downloaded file is empty or missing")

        metadata = await extract_metadata(local_input)

        thumb_key = f"thumbnails/{media_id}/default.jpg"
        thumb_local = f"/tmp/thumb_{media_id}.jpg"
        await generate_thumbnail(local_input, thumb_local)
        await storage_service.upload_file(thumb_local, thumb_key, "image/jpeg")

        sprite_key = f"thumbnails/{media_id}/sprite.jpg"
        sprite_local = f"/tmp/sprite_{media_id}.jpg"
        try:
            await generate_sprite_sheet(local_input, sprite_local)
            await storage_service.upload_file(sprite_local, sprite_key, "image/jpeg")
        except Exception:
            sprite_key = None

        variants = []
        for i, res in enumerate(RESOLUTIONS):
            if res["height"] <= metadata.get("height", 1080):
                result = await transcode_to_hls(local_input, output_dir, res, i)
                variants.append(result)

                variant_dir = os.path.join(output_dir, res["name"])
                for f in Path(variant_dir).glob("*"):
                    if f.is_file():
                        storage_path = f"hls/{media_id}/{res['name']}/{f.name}"
                        await storage_service.upload_file(
                            str(f), storage_path, "video/mp2t" if f.suffix == ".ts" else "application/vnd.apple.mpegurl"
                        )

        master_key = None
        if variants:
            master_key = await create_master_playlist(variants, output_dir)
            master_local = os.path.join(output_dir, "master.m3u8")
            if os.path.exists(master_local):
                await storage_service.upload_file(
                    master_local, master_key, "application/vnd.apple.mpegurl"
                )

        return {
            "metadata": metadata,
            "thumbnail_key": thumb_key,
            "sprite_key": sprite_key,
            "variants": variants,
            "master_playlist_key": master_key,
            "hls_base": f"hls/{media_id}",
        }

    finally:
        for path in [local_input, f"/tmp/thumb_{media_id}.jpg", f"/tmp/sprite_{media_id}.jpg"]:
            if os.path.exists(path):
                os.remove(path)
        if os.path.exists(output_dir):
            import shutil
            shutil.rmtree(output_dir, ignore_errors=True)


async def update_media_with_transcode_result(
    db: AsyncSession,
    media: MediaFile,
    result: dict,
) -> None:
    metadata = result["metadata"]
    media.duration_seconds = metadata.get("duration")
    media.width = metadata.get("width")
    media.height = metadata.get("height")
    media.fps = metadata.get("fps")
    media.bitrate = metadata.get("bitrate")
    media.codec = metadata.get("codec")
    media.audio_codec = metadata.get("audio_codec")
    media.thumbnail_key = result.get("thumbnail_key")
    media.master_playlist_key = result.get("master_playlist_key")
    media.hls_playlist_key = result.get("hls_base")
    media.status = MediaStatus.READY.value

    for v in result.get("variants", []):
        variant = VideoVariant(
            media_id=str(media.id),
            variant_type=v["variant"],
            url=f"{settings.CDN_URL}/{v['playlist_key']}",
            storage_key=v["playlist_key"],
            width=v["width"],
            height=v["height"],
            bitrate=int(v["bitrate"].replace("k", "")) * 1000,
            file_size=v["size"],
            format="hls",
            status="ready",
        )
        db.add(variant)

    await db.flush()
