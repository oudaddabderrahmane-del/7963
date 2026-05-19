from datetime import datetime, timezone, timedelta

from app.models.monetization import PremiumSubscription, AdCampaign, ContentBoost, Transaction


PREMIUM_PLANS = {
    "rider_pro": {
        "name": "Rider Pro",
        "price": 9.99,
        "interval": "month",
        "features": ["Advanced analytics", "Priority support", "Content boosting", "Sponsorship insights"],
    },
    "company_premium": {
        "name": "Company Premium",
        "price": 49.99,
        "interval": "month",
        "features": ["Unlimited campaigns", "AI talent scouting", "Advanced targeting", "Revenue analytics"],
    },
    "fan_premium": {
        "name": "Fan Premium",
        "price": 4.99,
        "interval": "month",
        "features": ["Ad-free experience", "Exclusive content", "Badge & perks", "Early access"],
    },
}


class MonetizationService:
    def __init__(self):
        self._redis = None

    async def _get_redis(self):
        if self._redis is None:
            import redis.asyncio as aioredis
            from app.config import settings
            self._redis = aioredis.from_url(settings.REDIS_URL, decode_responses=True)
        return self._redis

    def get_plans(self) -> dict:
        return PREMIUM_PLANS

    async def create_subscription(self, db, user_id: str, plan_type: str) -> PremiumSubscription:
        plan = PREMIUM_PLANS.get(plan_type)
        if not plan:
            raise ValueError(f"Invalid plan type: {plan_type}")
        from sqlalchemy import select
        result = await db.execute(
            select(PremiumSubscription).where(PremiumSubscription.user_id == user_id)
        )
        existing = result.scalar_one_or_none()
        if existing:
            existing.plan_type = plan_type
            existing.status = "active"
            existing.amount = plan["price"]
            existing.interval = plan["interval"]
            existing.current_period_start = datetime.now(timezone.utc)
            existing.current_period_end = datetime.now(timezone.utc) + timedelta(days=30)
            sub = existing
        else:
            sub = PremiumSubscription(
                user_id=user_id,
                plan_type=plan_type,
                status="active",
                amount=plan["price"],
                interval=plan["interval"],
                current_period_start=datetime.now(timezone.utc),
                current_period_end=datetime.now(timezone.utc) + timedelta(days=30),
            )
            db.add(sub)
        await db.flush()

        txn = Transaction(
            user_id=user_id,
            transaction_type="subscription",
            amount=plan["price"],
            status="completed",
            description=f"Subscription: {plan_type}",
        )
        db.add(txn)
        return sub

    async def get_user_subscription(self, db, user_id: str) -> PremiumSubscription | None:
        from sqlalchemy import select
        result = await db.execute(
            select(PremiumSubscription).where(
                PremiumSubscription.user_id == user_id,
                PremiumSubscription.status == "active",
            )
        )
        return result.scalar_one_or_none()

    async def cancel_subscription(self, db, subscription_id: str, user_id: str) -> bool:
        from sqlalchemy import select
        result = await db.execute(
            select(PremiumSubscription).where(
                PremiumSubscription.id == subscription_id,
                PremiumSubscription.user_id == user_id,
            )
        )
        sub = result.scalar_one_or_none()
        if not sub:
            return False
        sub.status = "cancelled"
        sub.cancelled_at = datetime.now(timezone.utc)
        return True

    async def create_campaign(self, db, company_id: str, data: dict) -> AdCampaign:
        campaign = AdCampaign(
            company_id=company_id,
            title=data.get("title", "Untitled Campaign"),
            ad_type=data.get("ad_type", "feed"),
            budget_total=data.get("budget_total", 1000),
            cpm_bid=data.get("cpm_bid", 5.0),
            target_url=data.get("target_url"),
            targeting=data.get("targeting"),
            started_at=datetime.now(timezone.utc),
        )
        db.add(campaign)
        await db.flush()
        return campaign

    async def get_campaign_analytics(self, db, campaign_id: str) -> dict:
        from sqlalchemy import select
        result = await db.execute(select(AdCampaign).where(AdCampaign.id == campaign_id))
        campaign = result.scalar_one_or_none()
        if not campaign:
            return {}
        ctr = round(campaign.clicks / max(campaign.impressions, 1) * 100, 2)
        spend_pct = round(campaign.budget_spent / max(campaign.budget_total, 1) * 100, 2)
        return {
            "id": campaign.id,
            "title": campaign.title,
            "ad_type": campaign.ad_type,
            "is_active": campaign.is_active,
            "impressions": campaign.impressions,
            "clicks": campaign.clicks,
            "conversions": campaign.conversions,
            "ctr": ctr,
            "budget_total": campaign.budget_total,
            "budget_spent": campaign.budget_spent,
            "budget_remaining": round(campaign.budget_total - campaign.budget_spent, 2),
            "spend_pct": spend_pct,
            "started_at": campaign.started_at.isoformat() if campaign.started_at else None,
            "ended_at": campaign.ended_at.isoformat() if campaign.ended_at else None,
        }

    async def create_boost(self, db, user_id: str, content_id: str, content_type: str,
                           boost_type: str, amount: float) -> ContentBoost:
        multiplier = 1.0
        if amount >= 100:
            multiplier = 2.0
        elif amount >= 50:
            multiplier = 1.5
        boost = ContentBoost(
            user_id=user_id,
            content_id=content_id,
            content_type=content_type,
            boost_type=boost_type,
            amount=amount,
            multiplier=multiplier,
            expires_at=datetime.now(timezone.utc) + timedelta(days=7),
        )
        db.add(boost)
        await db.flush()

        txn = Transaction(
            user_id=user_id,
            transaction_type="boost",
            amount=amount,
            status="completed",
            description=f"Boost: {content_type}/{content_id}",
        )
        db.add(txn)

        try:
            r = await self._get_redis()
            import json
            await r.setex(f"boost:{content_id}", 604800, json.dumps({
                "content_id": content_id,
                "multiplier": multiplier,
                "expires_at": boost.expires_at.isoformat(),
            }, default=str))
        except Exception:
            pass

        return boost

    async def create_stripe_payment(self, amount: float, currency: str = "usd",
                                    description: str | None = None) -> dict:
        import uuid
        payment_intent_id = f"pi_{uuid.uuid4().hex}"
        client_secret = f"{payment_intent_id}_secret_{uuid.uuid4().hex[:16]}"
        return {
            "payment_intent_id": payment_intent_id,
            "client_secret": client_secret,
            "amount": amount,
            "currency": currency,
        }

    async def confirm_payment(self, payment_intent_id: str) -> bool:
        return True

    async def get_revenue_stats(self, db) -> dict:
        from sqlalchemy import text as sa_text
        total_revenue = await db.execute(sa_text("SELECT COALESCE(SUM(amount), 0) FROM transactions WHERE status = 'completed'"))
        by_type = await db.execute(sa_text("""
            SELECT transaction_type, COUNT(*) as count, COALESCE(SUM(amount), 0) as total
            FROM transactions WHERE status = 'completed'
            GROUP BY transaction_type
        """))
        recent = await db.execute(sa_text("""
            SELECT COALESCE(SUM(amount), 0) FROM transactions
            WHERE status = 'completed' AND created_at >= NOW() - INTERVAL '30 days'
        """))
        return {
            "total_revenue": round(float(total_revenue.scalar()), 2),
            "revenue_last_30_days": round(float(recent.scalar()), 2),
            "breakdown": {
                row[0]: {"count": row[1], "total": round(float(row[2]), 2)}
                for row in by_type.fetchall()
            },
        }
