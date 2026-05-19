from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, desc

from app.core.database import db
from app.models.user import User
from app.models.company import CompanyProfile
from app.schemas.company import CompanyProfileCreate, CompanyProfileResponse
from app.middleware.auth import require_auth, require_role

router = APIRouter(prefix="/api/v1/companies", tags=["companies"])


@router.post("/profile", response_model=CompanyProfileResponse)
async def create_company_profile(profile_data: CompanyProfileCreate, user: User = Depends(require_auth)):
    existing = await db.fetch_one(select(CompanyProfile).where(CompanyProfile.user_id == user.id))
    if existing:
        raise HTTPException(status_code=400, detail="Company profile already exists")

    profile = CompanyProfile(
        user_id=user.id,
        company_name=profile_data.company_name,
        industry=profile_data.industry,
        description=profile_data.description,
        website=profile_data.website,
        logo_url=profile_data.logo_url,
        size=profile_data.size,
        headquarters=profile_data.headquarters,
    )
    async with db.get_session() as session:
        session.add(profile)
        await session.commit()
        await session.refresh(profile)

    return CompanyProfileResponse.model_validate(profile)


@router.get("/profile/me", response_model=CompanyProfileResponse)
async def get_my_company_profile(user: User = Depends(require_auth)):
    profile = await db.fetch_one(select(CompanyProfile).where(CompanyProfile.user_id == user.id))
    if not profile:
        raise HTTPException(status_code=404, detail="Company profile not found")
    return CompanyProfileResponse.model_validate(profile)


@router.get("/{company_id}", response_model=CompanyProfileResponse)
async def get_company_profile(company_id: str):
    profile = await db.fetch_one(select(CompanyProfile).where(CompanyProfile.id == company_id))
    if not profile:
        raise HTTPException(status_code=404, detail="Company not found")
    return CompanyProfileResponse.model_validate(profile)


@router.get("/search")
async def search_companies(
    industry: Optional[str] = Query(None),
    query: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
):
    q = select(CompanyProfile)
    if industry:
        q = q.where(CompanyProfile.industry == industry)
    if query:
        q = q.where(CompanyProfile.company_name.ilike(f"%{query}%"))
    q = q.order_by(desc(CompanyProfile.is_verified)).offset((page - 1) * page_size).limit(page_size)

    rows = await db.fetch_all(q)
    return {
        "success": True,
        "data": [CompanyProfileResponse.model_validate(r).model_dump() for r in rows],
        "page": page,
        "page_size": page_size,
    }
