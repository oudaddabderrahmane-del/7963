from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile, File
from app.models.user import User
from app.middleware.auth import require_auth
from app.services.media_pipeline import media_pipeline
from sqlalchemy import select
from app.core.database import db
from app.models.media import MediaFile

router = APIRouter(prefix="/api/v1/media", tags=["media"])


@router.post("/upload")
async def upload_file(
    file: UploadFile = File(...),
    user: User = Depends(require_auth),
):
    is_valid, msg = media_pipeline.validate_file(file.content_type or "", file.size or 0)
    if not is_valid:
        raise HTTPException(status_code=400, detail=msg)

    file_data = await file.read()
    media = await media_pipeline.store_raw_file(
        str(user.id), file_data, file.filename or "unknown", file.content_type or "application/octet-stream"
    )

    if media.file_type == "image":
        await media_pipeline.process_image(str(media.id))
    elif media.file_type == "video":
        await media_pipeline.process_video(str(media.id))

    return {
        "success": True,
        "data": {
            "id": str(media.id),
            "file_type": media.file_type,
            "processing_status": media.processing_status,
            "thumbnail_url": media.thumbnail_path,
            "file_size_bytes": media.file_size_bytes,
        },
    }


@router.get("/{media_id}")
async def get_media(media_id: str):
    media = await db.fetch_one(select(MediaFile).where(MediaFile.id == media_id))
    if not media:
        raise HTTPException(status_code=404, detail="Media not found")
    return {
        "success": True,
        "data": {
            "id": str(media.id),
            "file_type": media.file_type,
            "mime_type": media.mime_type,
            "width": media.width,
            "height": media.height,
            "duration_seconds": media.duration_seconds,
            "is_processed": media.is_processed,
            "thumbnail_url": media.thumbnail_path,
            "variants": [
                {"type": v.variant_type, "width": v.width, "height": v.height}
                for v in media.variants
            ],
        },
    }


@router.get("/{media_id}/url")
async def get_media_url(media_id: str, variant: str = Query("original", pattern="^(original|720p|480p|thumbnail)$")):
    url = await media_pipeline.get_media_url(media_id, variant)
    if not url:
        raise HTTPException(status_code=404, detail="Media not found")
    return {"success": True, "data": {"url": url, "variant": variant}}
