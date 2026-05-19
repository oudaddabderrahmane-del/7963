from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from app.models.user import User
from app.models.company import CompanyProfile
from app.middleware.auth import require_auth, require_role
from app.services.monetization_engine import monetization_engine
from sqlalchemy import select

router = APIRouter(prefix="/api/v1/monetization", tags=["monetization"])


@router.get("/plans")
async def get_plans():
    return {"success": True, "data": monetization_engine.get_plans()}


@router.post("/subscriptions")
async def create_subscription(data: dict, user: User = Depends(require_auth)):
    plan_type = data.get("plan_type", "")
    if plan_type not in monetization_engine.PREMIUM_PLANS:
        raise HTTPException(status_code=400, detail="Invalid plan")
    try:
        sub = await monetization_engine.create_subscription(str(user.id), plan_type)
        return {"success": True, "data": {"id": str(sub.id), "plan_type": sub.plan_type, "status": sub.status}}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/subscriptions")
async def get_subscription(user: User = Depends(require_auth)):
    sub = await monetization_engine.get_user_subscription(str(user.id))
    return {"success": True, "data": sub}


@router.delete("/subscriptions/{subscription_id}")
async def cancel_subscription(subscription_id: str, user: User = Depends(require_auth)):
    ok = await monetization_engine.cancel_subscription(subscription_id, str(user.id))
    if not ok:
        raise HTTPException(status_code=404, detail="Subscription not found")
    return {"success": True}


@router.post("/campaigns")
async def create_campaign(data: dict, user: User = Depends(require_role("company"))):
    company = await db.fetch_one(select(CompanyProfile).where(CompanyProfile.user_id == user.id))
    if not company:
        raise HTTPException(status_code=400, detail="Create a company profile first")
    campaign = await monetization_engine.create_campaign(str(company.id), data)
    return {"success": True, "data": {"id": str(campaign.id), "title": campaign.title}}


@router.get("/campaigns/{campaign_id}")
async def get_campaign_analytics(campaign_id: str):
    analytics = await monetization_engine.get_campaign_analytics(campaign_id)
    return {"success": True, "data": analytics}


@router.post("/boosts")
async def create_boost(data: dict, user: User = Depends(require_auth)):
    content_id = data.get("content_id", "")
    content_type = data.get("content_type", "")
    amount = data.get("amount", 0)
    if not content_id or not content_type or amount <= 0:
        raise HTTPException(status_code=400, detail="content_id, content_type, and amount > 0 required")
    boost = await monetization_engine.create_boost(str(user.id), content_id, content_type, "promote", amount)
    return {"success": True, "data": {"id": str(boost.id), "amount": amount}}


@router.post("/payments/create-intent")
async def create_payment_intent(data: dict):
    amount = data.get("amount", 0)
    currency = data.get("currency", "usd")
    description = data.get("description", "7963 Payment")
    if amount <= 0:
        raise HTTPException(status_code=400, detail="Amount must be > 0")
    intent = await monetization_engine.create_stripe_payment(amount, currency, description)
    return {"success": True, "data": intent}


@router.get("/stats")
async def revenue_stats():
    stats = await monetization_engine.get_revenue_stats()
    return {"success": True, "data": stats}
