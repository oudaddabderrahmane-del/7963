from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, desc, asc, func

from app.core.database import db
from app.models.user import User
from app.models.rider import RiderProfile, RiderCV, RiderStat
from app.schemas.rider import RiderProfileCreate, RiderProfileResponse, RiderSearchParams
from app.middleware.auth import require_auth, require_role
from app.services.scoring_service import scoring_service

router = APIRouter(prefix="/api/v1/riders", tags=["riders"])


@router.post("/profile", response_model=RiderProfileResponse)
async def create_rider_profile(profile_data: RiderProfileCreate, user: User = Depends(require_auth)):
    existing = await db.fetch_one(select(RiderProfile).where(RiderProfile.user_id == user.id))
    if existing:
        raise HTTPException(status_code=400, detail="Rider profile already exists")

    profile = RiderProfile(
        user_id=user.id,
        category=profile_data.category,
        bio=profile_data.bio,
        team=profile_data.team,
        nationality=profile_data.nationality,
        birth_date=profile_data.birth_date,
    )
    async with db.get_session() as session:
        session.add(profile)
        await session.commit()
        await session.refresh(profile)

    return RiderProfileResponse.model_validate(profile)


@router.get("/profile/me", response_model=RiderProfileResponse)
async def get_my_profile(user: User = Depends(require_auth)):
    profile = await db.fetch_one(select(RiderProfile).where(RiderProfile.user_id == user.id))
    if not profile:
        raise HTTPException(status_code=404, detail="Rider profile not found. Create one first.")
    return RiderProfileResponse.model_validate(profile)


@router.get("/{rider_id}", response_model=RiderProfileResponse)
async def get_rider_profile(rider_id: str):
    profile = await db.fetch_one(select(RiderProfile).where(RiderProfile.id == rider_id))
    if not profile:
        raise HTTPException(status_code=404, detail="Rider not found")
    return RiderProfileResponse.model_validate(profile)


@router.get("/search")
async def search_riders(
    category: Optional[str] = Query(None),
    country: Optional[str] = Query(None),
    min_score: Optional[float] = Query(None, ge=0, le=100),
    team: Optional[str] = Query(None),
    is_available: Optional[bool] = Query(None),
    sort_by: str = Query("rider_score", pattern="^(rider_score|wins|total_races)$"),
    sort_order: str = Query("desc"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
):
    query = select(RiderProfile)
    if category:
        query = query.where(RiderProfile.category == category)
    if country:
        query = query.where(RiderProfile.nationality == country)
    if min_score is not None:
        query = query.where(RiderProfile.rider_score >= min_score)
    if team:
        query = query.where(RiderProfile.team.ilike(f"%{team}%"))
    if is_available is not None:
        query = query.where(RiderProfile.is_available == is_available)

    order_col = getattr(RiderProfile, sort_by, RiderProfile.rider_score)
    query = query.order_by(desc(order_col) if sort_order == "desc" else asc(order_col))
    query = query.offset((page - 1) * page_size).limit(page_size)

    rows = await db.fetch_all(query)
    return {
        "success": True,
        "data": [RiderProfileResponse.model_validate(r).model_dump() for r in rows],
        "page": page,
        "page_size": page_size,
    }


@router.delete("/profile")
async def delete_rider_profile(user: User = Depends(require_role("rider"))):
    async with db.get_session() as session:
        profile = await session.execute(
            select(RiderProfile).where(RiderProfile.user_id == user.id)
        )
        profile = profile.scalar_one_or_none()
        if not profile:
            raise HTTPException(status_code=404, detail="Profile not found")
        await session.delete(profile)
        await session.commit()
    return {"success": True, "message": "Rider profile deleted"}
