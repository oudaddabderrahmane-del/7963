from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from app.core.database import db
from app.models.user import User
from app.middleware.auth import require_auth, optional_auth
from app.services.feed_engine import feed_ranking_service
from app.services.virality_engine import virality_detector

router = APIRouter(prefix="/api/v1/feed", tags=["feed"])


@router.get("/")
async def get_feed(
    feed_type: str = Query("trending", pattern="^(trending|latest|following|viral)$"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    user: User | None = Depends(optional_auth),
):
    user_id = str(user.id) if user else None
    return await feed_ranking_service.get_personalized_feed(user_id, feed_type, page, page_size)


@router.post("/engage")
async def record_engagement(
    data: dict,
    user: User = Depends(require_auth),
):
    content_id = data.get("content_id")
    content_type = data.get("content_type", "post")
    signal_type = data.get("signal_type", "view")
    signal_value = data.get("signal_value", 1.0)
    session_id = data.get("session_id")

    if not content_id:
        raise HTTPException(status_code=400, detail="content_id required")

    await feed_ranking_service.record_engagement(
        str(user.id), content_id, content_type, signal_type, signal_value, session_id
    )
    return {"success": True, "message": "Engagement recorded"}


@router.get("/trending")
async def trending_content(limit: int = Query(20, ge=1, le=100)):
    items = await feed_ranking_service.get_trending_content(limit)
    return {"success": True, "data": items}


@router.post("/virality/scan")
async def scan_virality():
    results = await virality_detector.scan_for_viral_content()
    return {"success": True, "viral_count": len(results), "data": results}


@router.get("/virality/trending")
async def viral_trending(limit: int = Query(50, ge=1, le=200)):
    items = await virality_detector.get_viral_trending(limit)
    return {"success": True, "data": items}
