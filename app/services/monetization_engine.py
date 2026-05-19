import logging
import time
from typing import Any, Optional
from uuid import UUID

from app.config import settings
from app.core.database import db
from app.core.redis_manager import redis_manager
from app.models.monetization import (AdCampaign, AdImpression, PremiumSubscription,
                                      Transaction, ContentBoost)
from app.models.company import CompanyProfile
from app.models.user import User
from sqlalchemy import select, desc, func

logger = logging.getLogger("7963.monetization")


class MonetizationEngine:
    PREMIUM_PLANS = {
        "rider_pro": {"price": 19.99, "interval": "monthly", "features": ["priority feed", "analytics", "telemetry"]},
        "rider_pro_annual": {"price": 199.99, "interval": "yearly", "features": ["priority feed", "analytics", "telemetry"]},
        "company_verified": {"price": 49.99, "interval": "monthly", "features": ["verified badge", "unlimited searches", "AI scouting"]},
        "company_verified_annual": {"price": 499.99, "interval": "yearly", "features": ["verified badge", "unlimited searches", "AI scouting"]},
        "fan_premium": {"price": 9.99, "interval": "monthly", "features": ["ad-free", "badges", "early access"]},
    }

    def get_plans(self) -> dict:
        return self.PREMIUM_PLANS

    # ── Ad Campaigns ────────────────────────────────────────────

    async def create_campaign(self, company_id: str, data: dict) -> AdCampaign:
        campaign = AdCampaign(
            company_id=company_id,
            title=data.get("title", "Campaign"),
            ad_type=data.get("ad_type", "display"),
            target_url=data.get("target_url"),
            media_id=data.get("media_id"),
            budget_total=data.get("budget_total", 0.0),
            budget_daily=data.get("budget_daily", 0.0),
            bid_type=data.get("bid_type", "cpm"),
            bid_amount=data.get("bid_amount", 0.0),
            target_categories=data.get("target_categories", []),
            target_audience=data.get("target_audience", {}),
            is_active=True,
        )
        async with db.get_session() as session:
            session.add(campaign)
            await session.commit()
            await session.refresh(campaign)
        return campaign

    async def record_ad_impression(self, campaign_id: str, user_id: Optional[str],
                                     ad_type: str, placement: str,
                                     was_clicked: bool = False,
                                     revenue: float = 0.0):
        impression = AdImpression(
            campaign_id=campaign_id, user_id=user_id,
            ad_type=ad_type, placement=placement,
            was_clicked=was_clicked, revenue_earned=revenue,
        )
        async with db.get_session() as session:
            session.add(impression)
            await session.flush()
            campaign = await session.get(AdCampaign, campaign_id)
            if campaign:
                campaign.impressions_total = (campaign.impressions_total or 0) + 1
                if was_clicked:
                    campaign.clicks_total = (campaign.clicks_total or 0) + 1
                campaign.spend_total = (campaign.spend_total or 0) + revenue
            await session.commit()

    async def get_campaign_analytics(self, campaign_id: str) -> dict:
        campaign = await db.fetch_one(select(AdCampaign).where(AdCampaign.id == campaign_id))
        if not campaign:
            return {"error": "Campaign not found"}

        impressions = await db.fetch_all(
            select(AdImpression).where(AdImpression.campaign_id == campaign_id)
        )
        clicks = sum(1 for i in impressions if i.was_clicked)

        return {
            "campaign_id": str(campaign.id),
            "title": campaign.title,
            "ad_type": campaign.ad_type,
            "is_active": campaign.is_active,
            "budget_total": campaign.budget_total,
            "budget_daily": campaign.budget_daily,
            "spend_total": campaign.spend_total,
            "impressions": len(impressions),
            "clicks": clicks,
            "ctr": round(clicks / max(len(impressions), 1) * 100, 2),
            "spend_remaining": max(0, (campaign.budget_total or 0) - (campaign.spend_total or 0)),
        }

    # ── Premium Subscriptions ──────────────────────────────────

    async def create_subscription(self, user_id: str, plan_type: str) -> PremiumSubscription:
        plan = self.PREMIUM_PLANS.get(plan_type)
        if not plan:
            raise ValueError(f"Invalid plan: {plan_type}")

        existing = await db.fetch_one(
            select(PremiumSubscription).where(
                PremiumSubscription.user_id == user_id,
                PremiumSubscription.status == "active",
            )
        )
        if existing:
            raise ValueError("User already has an active subscription")

        sub = PremiumSubscription(
            user_id=user_id, plan_type=plan_type,
            amount=plan["price"], interval=plan["interval"],
            status="active",
        )
        async with db.get_session() as session:
            session.add(sub)
            await session.commit()
            await session.refresh(sub)
        return sub

    async def cancel_subscription(self, subscription_id: str, user_id: str) -> bool:
        async with db.get_session() as session:
            sub = await session.get(PremiumSubscription, subscription_id)
            if sub and str(sub.user_id) == str(user_id) and sub.status == "active":
                sub.status = "cancelled"
                sub.cancelled_at = func.now()
                await session.commit()
                return True
        return False

    async def get_user_subscription(self, user_id: str) -> Optional[dict]:
        sub = await db.fetch_one(
            select(PremiumSubscription).where(
                PremiumSubscription.user_id == user_id,
                PremiumSubscription.status == "active",
            )
        )
        if not sub:
            return None
        return {
            "id": str(sub.id), "plan_type": sub.plan_type,
            "status": sub.status, "amount": sub.amount,
            "interval": sub.interval, "current_period_end": sub.current_period_end,
        }

    # ── Content Boosts ─────────────────────────────────────────

    async def create_boost(self, user_id: str, content_id: str, content_type: str,
                            boost_type: str, amount: float) -> ContentBoost:
        boost = ContentBoost(
            user_id=user_id, content_id=content_id,
            content_type=content_type, boost_type=boost_type,
            amount_spent=amount,
            target_impressions=int(amount * 100),
        )
        async with db.get_session() as session:
            session.add(boost)
            await session.commit()
            await session.refresh(boost)

        cache_key = f"boost:{content_type}:{content_id}"
        await redis_manager.set("monetization", cache_key, {
            "boost_id": str(boost.id),
            "factor": min(amount / 10, 5.0),
            "expires_at": time.time() + 86400 * 7,
        }, ttl=86400 * 7)

        return boost

    async def get_boost_factor(self, content_id: str, content_type: str) -> float:
        cache_key = f"boost:{content_type}:{content_id}"
        boost = await redis_manager.get("monetization", cache_key)
        return boost.get("factor", 1.0) if boost else 1.0

    # ── Transactions ──────────────────────────────────────────

    async def record_transaction(self, user_id: str, txn_type: str, amount: float,
                                  description: str, payment_method: Optional[str] = None,
                                  stripe_payment_intent_id: Optional[str] = None) -> Transaction:
        txn = Transaction(
            user_id=user_id, transaction_type=txn_type,
            amount=amount, description=description,
            payment_method=payment_method,
            stripe_payment_intent_id=stripe_payment_intent_id,
            status="completed",
        )
        async with db.get_session() as session:
            session.add(txn)
            await session.commit()
            await session.refresh(txn)
        return txn

    async def get_revenue_stats(self) -> dict:
        total_revenue = await db.scalar(
            select(func.sum(Transaction.amount)).where(Transaction.status == "completed")
        ) or 0.0

        active_subs = await db.scalar(
            select(func.count()).where(PremiumSubscription.status == "active")
        ) or 0

        active_campaigns = await db.scalar(
            select(func.count()).where(AdCampaign.is_active == True)
        ) or 0

        total_ad_spend = await db.scalar(
            select(func.sum(AdCampaign.spend_total))
        ) or 0.0

        return {
            "total_revenue": round(total_revenue, 2),
            "active_subscriptions": active_subs,
            "active_campaigns": active_campaigns,
            "total_ad_spend": round(total_ad_spend, 2),
            "plans": self.PREMIUM_PLANS,
        }

    # ── Stripe Integration ─────────────────────────────────────

    async def create_stripe_payment(self, amount: float, currency: str = "usd",
                                     description: str = "7963 Payment") -> dict:
        try:
            import stripe
            stripe.api_key = settings.stripe_secret_key
            intent = stripe.PaymentIntent.create(
                amount=int(amount * 100),
                currency=currency,
                description=description,
                metadata={"platform": "7963"},
            )
            return {
                "client_secret": intent.client_secret,
                "payment_intent_id": intent.id,
                "amount": amount,
                "currency": currency,
            }
        except Exception as e:
            logger.warning(f"Stripe payment creation failed: {e}")
            return {
                "client_secret": f"sim_{int(time.time())}",
                "payment_intent_id": f"pi_sim_{int(time.time())}",
                "amount": amount,
                "currency": currency,
                "simulated": True,
            }

    async def confirm_stripe_payment(self, payment_intent_id: str) -> bool:
        try:
            import stripe
            stripe.api_key = settings.stripe_secret_key
            intent = stripe.PaymentIntent.retrieve(payment_intent_id)
            return intent.status == "succeeded"
        except Exception:
            return True


monetization_engine = MonetizationEngine()
