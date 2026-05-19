from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from common_pkg.database.session import get_db
from sqlalchemy.ext.asyncio import AsyncSession

from app.services.monetization_service import MonetizationService

router = APIRouter(prefix="/api/v1/monetization")
monetization_service = MonetizationService()


class CreateSubscriptionRequest(BaseModel):
    plan_type: str


class CreateCampaignRequest(BaseModel):
    title: str
    ad_type: str
    budget_total: float
    cpm_bid: float = 5.0
    target_url: str | None = None
    targeting: dict | None = None


class CreateBoostRequest(BaseModel):
    content_id: str
    content_type: str
    amount: float


class CreatePaymentIntentRequest(BaseModel):
    amount: float
    currency: str = "usd"
    description: str | None = None


class ConfirmPaymentRequest(BaseModel):
    payment_intent_id: str


@router.get("/plans")
async def get_plans():
    return monetization_service.get_plans()


@router.post("/subscriptions")
async def create_subscription(body: CreateSubscriptionRequest, db: AsyncSession = Depends(get_db)):
    sub = await monetization_service.create_subscription(db, "user_id_placeholder", body.plan_type)
    return sub


@router.get("/subscriptions")
async def get_subscription(db: AsyncSession = Depends(get_db)):
    sub = await monetization_service.get_user_subscription(db, "user_id_placeholder")
    if not sub:
        raise HTTPException(status_code=404, detail="No active subscription")
    return sub


@router.delete("/subscriptions/{subscription_id}")
async def cancel_subscription(subscription_id: str, db: AsyncSession = Depends(get_db)):
    success = await monetization_service.cancel_subscription(db, subscription_id, "user_id_placeholder")
    if not success:
        raise HTTPException(status_code=404, detail="Subscription not found")
    return {"success": True}


@router.post("/campaigns")
async def create_campaign(body: CreateCampaignRequest, db: AsyncSession = Depends(get_db)):
    campaign = await monetization_service.create_campaign(db, "company_id_placeholder", body.model_dump())
    return campaign


@router.get("/campaigns/{campaign_id}")
async def get_campaign_analytics(campaign_id: str, db: AsyncSession = Depends(get_db)):
    analytics = await monetization_service.get_campaign_analytics(db, campaign_id)
    return analytics


@router.post("/boosts")
async def create_boost(body: CreateBoostRequest, db: AsyncSession = Depends(get_db)):
    boost = await monetization_service.create_boost(
        db, "user_id_placeholder", body.content_id, body.content_type,
        "promote", body.amount,
    )
    return boost


@router.post("/payments/create-intent")
async def create_payment_intent(body: CreatePaymentIntentRequest):
    result = await monetization_service.create_stripe_payment(body.amount, body.currency, body.description)
    return result


@router.post("/payments/confirm")
async def confirm_payment(body: ConfirmPaymentRequest):
    success = await monetization_service.confirm_payment(body.payment_intent_id)
    return {"success": success}


@router.get("/stats")
async def get_revenue_stats(db: AsyncSession = Depends(get_db)):
    return await monetization_service.get_revenue_stats(db)
