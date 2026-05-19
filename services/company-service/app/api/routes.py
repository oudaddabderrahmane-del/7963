from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from common_pkg.database.session import get_db
from common_pkg.security.rbac import get_current_user
from app.services.company_service import (
    create_company_profile,
    update_company_profile,
    get_company_profile,
    search_companies,
    save_rider,
    remove_saved_rider,
    get_saved_riders,
    get_scout_recommendations,
)

router = APIRouter(prefix="/api/v1/companies", tags=["companies"])


@router.get("/profile")
async def get_my_profile(
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    profile = await get_company_profile(db, current_user["sub"])
    if not profile:
        raise HTTPException(status_code=404, detail="Company profile not found")
    return profile


@router.post("/profile")
async def create_profile(
    data: dict,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    profile = await create_company_profile(db, current_user["sub"], data)
    return profile


@router.put("/profile")
async def update_profile(
    data: dict,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    profile = await update_company_profile(db, current_user["sub"], data)
    return profile


@router.get("/{company_id}")
async def get_public_profile(
    company_id: str,
    db: AsyncSession = Depends(get_db),
):
    profile = await get_company_profile(db, company_id)
    if not profile:
        raise HTTPException(status_code=404, detail="Company not found")
    return profile


@router.get("/")
async def list_companies(
    industry: str = Query(None),
    company_size: str = Query(None),
    location: str = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    filters = {
        k: v
        for k, v in {
            "industry": industry,
            "company_size": company_size,
            "location": location,
        }.items()
        if v
    }
    return await search_companies(db, filters, page, page_size)


@router.get("/saved-riders")
async def list_saved_riders(
    current_user: dict = Depends(get_current_user),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    return await get_saved_riders(db, current_user["sub"], page, page_size)


@router.post("/saved-riders/{rider_id}")
async def save_rider_profile(
    rider_id: str,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    await save_rider(db, current_user["sub"], rider_id)
    return {"message": "Rider saved successfully"}


@router.delete("/saved-riders/{rider_id}")
async def unsave_rider_profile(
    rider_id: str,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    await remove_saved_rider(db, current_user["sub"], rider_id)
    return {"message": "Rider removed from saved"}


@router.get("/scout/recommendations")
async def scout_recommendations(
    sport: str = Query(None),
    discipline: str = Query(None),
    skill: str = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    filters = {
        k: v
        for k, v in {
            "sport": sport,
            "discipline": discipline,
            "skill": skill,
        }.items()
        if v
    }
    return await get_scout_recommendations(db, current_user["sub"], filters, page, page_size)
