import json
import uuid
import os
from fastapi import UploadFile
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from common_pkg.config import settings
from app.models.media import MediaFile, MediaVariant
from app.services.storage_service import storage_service

try:
    from redis.asyncio import Redis
    redis_client = Redis.from_url(settings.REDIS_URL, decode_responses=True)
except Exception:
    redis_client = None

ALLOWED_MIME_TYPES = {
    "image/jpeg": "image",
    "image/png": "image",
    "image/webp": "image",
    "image/gif": "image",
    "video/mp4": "video",
    "video/webm": "video",
    "video/quicktime": "video",
    "video/x-msvideo": "video",
    "audio/mpeg": "audio",
    "audio/wav": "audio",
    "audio/flac": "audio",
}

MAX_FILE_SIZE = 2 * 1024 * 1024 * 1024  # 2GB


async def _get_cached(key: str) -> str | None:
    if not redis_client:
        return None
    try:
        return await redis_client.get(key)
    except Exception:
        return None


async def _set_cache(key: str, value: str, ttl: int = 300) -> None:
    if not redis_client:
        return
    try:
        await redis_client.setex(key, ttl, value)
    except Exception:
        pass


def validate_file(file: UploadFile) -> bool:
    if file.content_type not in ALLOWED_MIME_TYPES:
        return False
    return True


async def upload_to_s3(file: UploadFile, path: str) -> str:
    content_type = file.content_type or "application/octet-stream"
    file.file.seek(0, os.SEEK_END)
    size = file.file.tell()
    if size > MAX_FILE_SIZE:
        raise ValueError("File exceeds maximum allowed size")
    file.file.seek(0)
    url = await storage_service.upload_fileobj(file.file, path, content_type)
    return url


async def generate_presigned_url(file_name: str, content_type: str) -> dict:
    key = f"uploads/{uuid.uuid4()}/{file_name}"
    post_data = await storage_service.generate_presigned_post(key, content_type)
    return {
        "upload_url": post_data["url"],
        "fields": post_data["fields"],
        "media_id": str(uuid.uuid4()),
        "key": key,
    }


async def create_media_record(
    db: AsyncSession,
    user_id: str,
    file_data: dict,
) -> MediaFile:
    file: UploadFile = file_data["file"]
    key = f"uploads/{user_id}/{uuid.uuid4()}_{file.filename}"
    record = MediaFile(
        user_id=user_id,
        file_name=file.filename or "unknown",
        file_size=0,
        mime_type=file.content_type or "application/octet-stream",
        content_type=file_data.get("content_type", "video"),
        original_url=file_data.get("url", ""),
        storage_key=key,
        status="uploading",
        metadata_json=file_data.get("metadata"),
    )
    db.add(record)
    await db.flush()
    return record


async def get_streaming_url(media_id: str, resolution: str) -> dict:
    cache_key = f"stream_url:{media_id}:{resolution}"
    cached = await _get_cached(cache_key)
    if cached:
        return json.loads(cached)
    result = {"media_id": media_id, "resolution": resolution, "url": f"https://cdn.7963.com/media/{media_id}/stream/{resolution}"}
    await _set_cache(cache_key, json.dumps(result))
    return result


async def get_thumbnail_url(media_id: str, size: str) -> str:
    cache_key = f"thumb_url:{media_id}:{size}"
    cached = await _get_cached(cache_key)
    if cached:
        return cached
    url = f"https://cdn.7963.com/media/{media_id}/thumbnail/{size}"
    await _set_cache(cache_key, url)
    return url


async def delete_media(db: AsyncSession, media_id: str) -> bool:
    result = await db.execute(select(MediaFile).where(MediaFile.id == media_id))
    record = result.scalar_one_or_none()
    if not record:
        return False
    await storage_service.delete_file(record.storage_key)
    result2 = await db.execute(select(MediaVariant).where(MediaVariant.media_id == media_id))
    variants = result2.scalars().all()
    for v in variants:
        await storage_service.delete_file(v.storage_key)
        await db.delete(v)
    await db.delete(record)
    return True


async def process_media(media_id: str) -> None:
    pass


async def get_media_stats() -> dict:
    return {
        "total_media": 0,
        "total_size_bytes": 0,
        "total_variants": 0,
        "cdn_url": "https://cdn.7963.com",
    }
