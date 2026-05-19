from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select

from app.core.database import db
from app.models.user import User
from app.middleware.auth import require_auth, optional_auth
from app.services.ai_service import ai_service
from app.services.recommendation_service import recommendation_service
from app.services.scoring_service import scoring_service

router = APIRouter(prefix="/api/v1/ai", tags=["ai"])


@router.get("/recommendations/feed")
async def feed_recommendations(page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100), user: Optional[User] = Depends(optional_auth)):
    user_id = str(user.id) if user else "anonymous"
    results = await recommendation_service.get_feed_recommendations(user_id, page_size)
    return {"success": True, "data": results}


@router.get("/recommendations/riders")
async def rider_recommendations(top_k: int = Query(10, ge=1, le=50), user: Optional[User] = Depends(optional_auth)):
    user_id = str(user.id) if user else "anonymous"
    results = await recommendation_service.get_rider_recommendations(user_id, top_k)
    return {"success": True, "data": results}


@router.get("/talent-scout")
async def talent_scout(
    category: Optional[str] = Query(None),
    min_score: Optional[float] = Query(None, ge=0, le=100),
    country: Optional[str] = Query(None),
    top_k: int = Query(20, ge=1, le=100),
    user: User = Depends(require_auth),
):
    criteria = {}
    if category:
        criteria["category"] = category
    if min_score is not None:
        criteria["min_score"] = min_score
    if country:
        criteria["nationality"] = country

    results = await recommendation_service.get_talent_recommendations(str(user.id), criteria, top_k)
    return {"success": True, "data": results}


@router.get("/sponsorship-matches")
async def sponsorship_matches(top_k: int = Query(10, ge=1, le=50), user: User = Depends(require_auth)):
    from app.models.rider import RiderProfile
    rider = await db.fetch_one(select(RiderProfile).where(RiderProfile.user_id == user.id))
    if not rider:
        raise HTTPException(status_code=400, detail="Only riders can get sponsorship matches")
    results = await recommendation_service.get_sponsorship_matches(rider.id, top_k)
    return {"success": True, "data": results}


@router.post("/search/semantic")
async def semantic_search(data: dict):
    query = data.get("query", "")
    top_k = data.get("top_k", 20)
    if not query:
        raise HTTPException(status_code=400, detail="Query required")
    results = await ai_service.search_similar(query, top_k)
    return {"success": True, "data": results}
