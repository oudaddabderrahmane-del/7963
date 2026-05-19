from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from common_pkg.database.session import get_db
from common_pkg.security.rbac import get_current_user, require_roles
from app.services.rider_service import (
    create_rider_profile,
    update_rider_profile,
    get_rider_profile,
    search_riders,
    get_rider_stats,
    create_rider_cv,
    get_rider_cv,
    get_rankings,
    get_leaderboard,
)

router = APIRouter(prefix="/api/v1/riders", tags=["riders"])


@router.get("/profile")
async def get_my_profile(
    current_user: dict = Depends(require_roles(["rider", "admin"])),
    db: AsyncSession = Depends(get_db),
):
    profile = await get_rider_profile(db, current_user["sub"])
    if not profile:
        raise HTTPException(status_code=404, detail="Rider profile not found")
    return profile


@router.post("/profile")
async def create_profile(
    data: dict,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    profile = await create_rider_profile(db, current_user["sub"], data)
    return profile


@router.put("/profile")
async def update_profile(
    data: dict,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    profile = await update_rider_profile(db, current_user["sub"], data)
    return profile


@router.get("/{rider_id}")
async def get_public_profile(
    rider_id: str,
    db: AsyncSession = Depends(get_db),
):
    profile = await get_rider_profile(db, rider_id)
    if not profile:
        raise HTTPException(status_code=404, detail="Rider not found")
    return profile


@router.get("/")
async def list_riders(
    sport: str = Query(None),
    discipline: str = Query(None),
    vehicle: str = Query(None),
    location: str = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    filters = {
        k: v for k, v in {"sport": sport, "discipline": discipline, "vehicle_type": vehicle, "location": location}.items() if v
    }
    return await search_riders(db, filters, page, page_size)


@router.get("/{rider_id}/stats")
async def rider_stats(
    rider_id: str,
    db: AsyncSession = Depends(get_db),
):
    stats = await get_rider_stats(db, rider_id)
    if not stats:
        raise HTTPException(status_code=404, detail="Rider stats not found")
    return stats


@router.get("/{rider_id}/cv")
async def rider_cv(
    rider_id: str,
    db: AsyncSession = Depends(get_db),
):
    cv = await get_rider_cv(db, rider_id)
    if not cv:
        raise HTTPException(status_code=404, detail="CV not found")
    return cv


@router.post("/cv")
async def upsert_cv(
    data: dict,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    cv = await create_rider_cv(db, current_user["sub"], data)
    return cv


@router.get("/rankings")
async def rankings(
    category: str = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    return await get_rankings(db, category, page, page_size)


@router.get("/leaderboard")
async def leaderboard(
    time_period: str = Query("all_time"),
    category: str = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    return await get_leaderboard(db, time_period, category, page, page_size)
