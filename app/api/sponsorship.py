from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, desc

from app.core.database import db
from app.models.user import User
from app.models.company import CompanyProfile
from app.models.rider import RiderProfile
from app.models.sponsorship import SponsorshipDeal, SponsorshipContract
from app.middleware.auth import require_auth, require_role

router = APIRouter(prefix="/api/v1/sponsorship", tags=["sponsorship"])


@router.post("/deals")
async def create_deal(data: dict, user: User = Depends(require_role("company"))):
    company = await db.fetch_one(select(CompanyProfile).where(CompanyProfile.user_id == user.id))
    if not company:
        raise HTTPException(status_code=400, detail="Create a company profile first")

    deal = SponsorshipDeal(
        company_id=company.id,
        rider_id=data.get("rider_id"),
        title=data.get("title", "Sponsorship Deal"),
        description=data.get("description"),
        value_amount=data.get("value_amount", 0),
        currency=data.get("currency", "USD"),
        terms=data.get("terms", {}),
    )
    async with db.get_session() as session:
        session.add(deal)
        await session.commit()
        await session.refresh(deal)

    return {"success": True, "data": {"id": str(deal.id), "title": deal.title, "status": deal.status}}


@router.get("/deals")
async def list_deals(
    status_filter: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    user: User = Depends(require_auth),
):
    company = await db.fetch_one(select(CompanyProfile).where(CompanyProfile.user_id == user.id))
    rider = await db.fetch_one(select(RiderProfile).where(RiderProfile.user_id == user.id))

    query = select(SponsorshipDeal)
    if company:
        query = query.where(SponsorshipDeal.company_id == company.id)
    elif rider:
        query = query.where(SponsorshipDeal.rider_id == rider.id)
    else:
        return {"success": True, "data": [], "total": 0}

    if status_filter:
        query = query.where(SponsorshipDeal.status == status_filter)
    query = query.order_by(desc(SponsorshipDeal.created_at))
    query = query.offset((page - 1) * page_size).limit(page_size)
    rows = await db.fetch_all(query)

    return {
        "success": True,
        "data": [
            {
                "id": str(r.id),
                "company_id": str(r.company_id),
                "rider_id": str(r.rider_id),
                "title": r.title,
                "status": r.status,
                "value_amount": r.value_amount,
                "currency": r.currency,
                "is_signed_by_company": r.is_signed_by_company,
                "is_signed_by_rider": r.is_signed_by_rider,
                "created_at": r.created_at.isoformat() if r.created_at else None,
            }
            for r in rows
        ],
    }


@router.post("/deals/{deal_id}/sign")
async def sign_deal(deal_id: str, user: User = Depends(require_auth)):
    async with db.get_session() as session:
        deal = await session.get(SponsorshipDeal, deal_id)
        if not deal:
            raise HTTPException(status_code=404, detail="Deal not found")

        company = await db.fetch_one(select(CompanyProfile).where(CompanyProfile.user_id == user.id))
        if company and company.id == deal.company_id:
            deal.is_signed_by_company = True
        else:
            rider = await db.fetch_one(select(RiderProfile).where(RiderProfile.user_id == user.id))
            if rider and rider.id == deal.rider_id:
                deal.is_signed_by_rider = True
            else:
                raise HTTPException(status_code=403, detail="Not authorized to sign this deal")

        if deal.is_signed_by_company and deal.is_signed_by_rider:
            deal.status = "active"

        deal.signed_at = func.now()
        await session.commit()

    return {"success": True, "message": "Deal signed"}
