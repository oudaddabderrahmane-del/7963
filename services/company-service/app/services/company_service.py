import httpx
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.config import settings
from common_pkg.app.utils.helpers import paginate
from app.models.company import CompanyProfile, SavedRider


async def _rider_request(path: str, params: dict | None = None) -> dict:
    """Proxy request to rider-service for rider profile data."""
    base = settings.RIDER_SERVICE_URL
    async with httpx.AsyncClient(base_url=base, timeout=10.0) as client:
        resp = await client.get(f"/api/v1/riders{path}", params=params)
        resp.raise_for_status()
        return resp.json()


async def create_company_profile(
    db: AsyncSession, user_id: str, data: dict
) -> CompanyProfile:
    profile = CompanyProfile(user_id=user_id, **data)
    db.add(profile)
    await db.flush()
    await db.refresh(profile)
    return profile


async def update_company_profile(
    db: AsyncSession, user_id: str, data: dict
) -> CompanyProfile | None:
    result = await db.execute(
        select(CompanyProfile).where(CompanyProfile.user_id == user_id)
    )
    profile = result.scalar_one_or_none()
    if not profile:
        return None
    for key, value in data.items():
        if hasattr(profile, key) and value is not None:
            setattr(profile, key, value)
    await db.flush()
    await db.refresh(profile)
    return profile


async def get_company_profile(
    db: AsyncSession, company_id: str
) -> CompanyProfile | None:
    result = await db.execute(
        select(CompanyProfile).where(
            CompanyProfile.id == company_id, CompanyProfile.is_active == True
        )
    )
    return result.scalar_one_or_none()


async def search_companies(
    db: AsyncSession, filters: dict, page: int, page_size: int
) -> dict:
    query = select(CompanyProfile).where(CompanyProfile.is_active == True)
    for attr, value in filters.items():
        if value:
            query = query.where(
                getattr(CompanyProfile, attr).ilike(f"%{value}%")
            )
    query = query.order_by(CompanyProfile.is_verified.desc(), CompanyProfile.created_at.desc())
    items, total, page, pages = await paginate(query, page, page_size, db)
    return {
        "items": [c.__dict__ for c in items],
        "total": total,
        "page": page,
        "pages": pages,
    }


async def save_rider(db: AsyncSession, company_id: str, rider_id: str):
    existing = await db.execute(
        select(SavedRider).where(
            SavedRider.company_id == company_id,
            SavedRider.rider_id == rider_id,
        )
    )
    if existing.scalar_one_or_none():
        return
    sr = SavedRider(company_id=company_id, rider_id=rider_id)
    db.add(sr)
    await db.flush()


async def remove_saved_rider(db: AsyncSession, company_id: str, rider_id: str):
    result = await db.execute(
        select(SavedRider).where(
            SavedRider.company_id == company_id,
            SavedRider.rider_id == rider_id,
        )
    )
    sr = result.scalar_one_or_none()
    if sr:
        await db.delete(sr)
        await db.flush()


async def get_saved_riders(
    db: AsyncSession, company_id: str, page: int, page_size: int
) -> dict:
    result = await db.execute(
        select(SavedRider)
        .where(SavedRider.company_id == company_id)
        .order_by(SavedRider.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    )
    saved = result.scalars().all()
    total_result = await db.execute(
        select(SavedRider).where(SavedRider.company_id == company_id)
    )
    total = len(total_result.scalars().all())
    rider_ids = [sr.rider_id for sr in saved]
    riders = []
    for rid in rider_ids:
        try:
            riders.append(await _rider_request(f"/{rid}"))
        except Exception:
            riders.append({"id": rid, "error": "unavailable"})
    return {
        "items": riders,
        "total": total,
        "page": page,
        "pages": max(1, (total + page_size - 1) // page_size),
    }


async def get_scout_recommendations(
    db: AsyncSession,
    company_id: str,
    filters: dict,
    page: int,
    page_size: int,
) -> dict:
    query_params = {"page": page, "page_size": page_size} | {
        k: v for k, v in filters.items() if v
    }
    return await _rider_request("/", params=query_params)
