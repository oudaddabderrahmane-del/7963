from typing import Optional
from fastapi import APIRouter, HTTPException, Query
from app.services.cdn_engine import cdn_engine
from sqlalchemy import select
from app.core.database import db
from app.models.media import MediaFile

router = APIRouter(prefix="/api/v1/cdn", tags=["cdn"])


@router.get("/stream/{media_id}")
async def get_streaming_url(
    media_id: str,
    resolution: str = Query("720p", pattern="^(1080p|720p|480p|mobile)$"),
):
    result = await cdn_engine.get_streaming_url(media_id, resolution)
    if "error" in result:
        raise HTTPException(status_code=404, detail=result["error"])
    return {"success": True, "data": result}


@router.get("/thumbnail/{media_id}")
async def get_thumbnail(media_id: str, size: str = Query("medium", pattern="^(small|medium)$")):
    url = await cdn_engine.get_thumbnail_url(media_id, size)
    if not url:
        raise HTTPException(status_code=404, detail="Thumbnail not found")
    return {"success": True, "data": {"url": url, "size": size}}


@router.post("/prewarm/{media_id}")
async def prewarm_cache(media_id: str):
    media = await db.fetch_one(select(MediaFile).where(MediaFile.id == media_id))
    if not media:
        raise HTTPException(status_code=404, detail="Media not found")
    await cdn_engine.prewarm_cache(media_id)
    return {"success": True, "message": "Cache prewarmed"}


@router.get("/stats")
async def cdn_stats():
    stats = await cdn_engine.get_delivery_stats()
    return {"success": True, "data": stats}
