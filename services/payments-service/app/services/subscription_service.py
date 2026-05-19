from decimal import Decimal
from typing import Optional, Any
import uuid
from datetime import datetime, timezone, timedelta

from sqlalchemy import select, and_, func
from sqlalchemy.ext.asyncio import AsyncSession
import stripe

from app.models.payments import (
    Subscription,
    SubscriptionTier,
    SubscriptionStatus,
    Wallet,
    Transaction,
    TransactionType,
    TransactionStatus,
    RevenueShare,
)
from app.config import settings


class SubscriptionService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_subscription(
        self,
        user_id: str,
        creator_id: str,
        tier: SubscriptionTier,
        stripe_price_id: Optional[str] = None,
    ) -> Subscription:
        tier_prices = {
            SubscriptionTier.fan: Decimal("4.99"),
            SubscriptionTier.team: Decimal("9.99"),
            SubscriptionTier.sponsor: Decimal("24.99"),
        }
        price = tier_prices.get(tier, Decimal("4.99"))

        existing = await self.db.execute(
            select(Subscription).where(
                and_(
                    Subscription.user_id == user_id,
                    Subscription.creator_id == creator_id,
                    Subscription.status.in_([
                        SubscriptionStatus.active,
                        SubscriptionStatus.trialing,
                    ]),
                )
            )
        )
        if existing.scalar_one_or_none():
            raise ValueError("Active subscription already exists")

        stripe_subscription = None
        if stripe_price_id:
            try:
                stripe_subscription = stripe.Subscription.create(
                    customer=user_id,
                    items=[{"price": stripe_price_id}],
                    payment_behavior="default_incomplete",
                    expand=["latest_invoice.payment_intent"],
                    metadata={
                        "user_id": user_id,
                        "creator_id": creator_id,
                        "tier": tier.value,
                    },
                )
            except stripe.error.StripeError as e:
                raise ValueError(
                    f"Stripe subscription creation failed: {e}"
                )

        subscription = Subscription(
            id=uuid.uuid4(),
            user_id=user_id,
            creator_id=creator_id,
            tier=tier,
            price=price,
            currency="USD",
            status=SubscriptionStatus.active,
            stripe_subscription_id=stripe_subscription["id"]
            if stripe_subscription
            else None,
            current_period_start=datetime.now(timezone.utc),
            current_period_end=datetime.now(timezone.utc)
            + timedelta(days=30),
        )
        self.db.add(subscription)
        await self.db.commit()
        await self.db.refresh(subscription)
        return subscription

    async def cancel_subscription(
        self, subscription_id: uuid.UUID
    ) -> Subscription:
        result = await self.db.execute(
            select(Subscription).where(
                Subscription.id == subscription_id
            )
        )
        subscription = result.scalar_one_or_none()
        if subscription is None:
            raise ValueError("Subscription not found")
        if subscription.status not in [
            SubscriptionStatus.active,
            SubscriptionStatus.past_due,
            SubscriptionStatus.trialing,
        ]:
            raise ValueError(
                f"Cannot cancel subscription in status: {subscription.status.value}"
            )

        if subscription.stripe_subscription_id:
            try:
                stripe.Subscription.modify(
                    subscription.stripe_subscription_id,
                    cancel_at_period_end=True,
                )
            except stripe.error.StripeError:
                pass

        subscription.status = SubscriptionStatus.cancelled
        subscription.cancelled_at = datetime.now(timezone.utc)
        await self.db.commit()
        await self.db.refresh(subscription)
        return subscription

    async def get_subscriptions(
        self, user_id: str
    ) -> list[Subscription]:
        result = await self.db.execute(
            select(Subscription)
            .where(Subscription.user_id == user_id)
            .order_by(Subscription.created_at.desc())
        )
        return result.scalars().all()

    async def get_subscribers(
        self, creator_id: str
    ) -> list[Subscription]:
        result = await self.db.execute(
            select(Subscription)
            .where(
                and_(
                    Subscription.creator_id == creator_id,
                    Subscription.status.in_([
                        SubscriptionStatus.active,
                        SubscriptionStatus.trialing,
                    ]),
                )
            )
            .order_by(Subscription.created_at.desc())
        )
        return result.scalars().all()

    async def check_subscription(
        self, user_id: str, creator_id: str
    ) -> Optional[dict[str, Any]]:
        result = await self.db.execute(
            select(Subscription).where(
                and_(
                    Subscription.user_id == user_id,
                    Subscription.creator_id == creator_id,
                    Subscription.status.in_([
                        SubscriptionStatus.active,
                        SubscriptionStatus.trialing,
                    ]),
                )
            )
        )
        subscription = result.scalar_one_or_none()
        if subscription is None:
            return None
        return {
            "active": True,
            "tier": subscription.tier.value,
            "price": str(subscription.price),
            "current_period_end": subscription.current_period_end.isoformat()
            if subscription.current_period_end
            else None,
        }

    async def handle_subscription_webhook(
        self, event: dict[str, Any]
    ) -> dict[str, Any]:
        event_type = event.get("type", "")
        data = event.get("data", {}).get("object", {})

        if event_type == "customer.subscription.created":
            await self._sync_stripe_subscription(data)
        elif event_type == "customer.subscription.updated":
            await self._handle_subscription_update(data)
        elif event_type == "customer.subscription.deleted":
            await self._handle_subscription_deletion(data)
        elif event_type == "invoice.payment_succeeded":
            await self._handle_invoice_paid(data)
        elif event_type == "invoice.payment_failed":
            await self._handle_invoice_failed(data)

        return {"status": "processed", "type": event_type}

    async def _sync_stripe_subscription(
        self, data: dict
    ) -> None:
        stripe_id = data.get("id")
        metadata = data.get("metadata", {})
        user_id = metadata.get("user_id")
        creator_id = metadata.get("creator_id")
        tier_str = metadata.get("tier", "fan")

        if not user_id or not creator_id:
            return

        existing = await self.db.execute(
            select(Subscription).where(
                Subscription.stripe_subscription_id == stripe_id
            )
        )
        if existing.scalar_one_or_none():
            return

        subscription = Subscription(
            id=uuid.uuid4(),
            user_id=user_id,
            creator_id=creator_id,
            tier=SubscriptionTier(tier_str),
            price=Decimal(str(data.get("items", {}).get("data", [{}])[0].get("price", {}).get("unit_amount", 499) / 100)),
            currency="USD",
            status=SubscriptionStatus.active,
            stripe_subscription_id=stripe_id,
            current_period_start=datetime.fromtimestamp(
                data.get("current_period_start", 0), tz=timezone.utc
            ) if data.get("current_period_start") else None,
            current_period_end=datetime.fromtimestamp(
                data.get("current_period_end", 0), tz=timezone.utc
            ) if data.get("current_period_end") else None,
        )
        self.db.add(subscription)
        await self.db.commit()

    async def _handle_subscription_update(
        self, data: dict
    ) -> None:
        stripe_id = data.get("id")
        result = await self.db.execute(
            select(Subscription).where(
                Subscription.stripe_subscription_id == stripe_id
            )
        )
        subscription = result.scalar_one_or_none()
        if not subscription:
            return

        stripe_status = data.get("status")
        status_map = {
            "active": SubscriptionStatus.active,
            "past_due": SubscriptionStatus.past_due,
            "unpaid": SubscriptionStatus.unpaid,
            "canceled": SubscriptionStatus.cancelled,
            "trialing": SubscriptionStatus.trialing,
            "incomplete": SubscriptionStatus.past_due,
            "incomplete_expired": SubscriptionStatus.cancelled,
        }
        new_status = status_map.get(stripe_status)
        if new_status:
            subscription.status = new_status
        if data.get("canceled_at"):
            subscription.cancelled_at = datetime.fromtimestamp(
                data["canceled_at"], tz=timezone.utc
            )
        if data.get("current_period_start"):
            subscription.current_period_start = datetime.fromtimestamp(
                data["current_period_start"], tz=timezone.utc
            )
        if data.get("current_period_end"):
            subscription.current_period_end = datetime.fromtimestamp(
                data["current_period_end"], tz=timezone.utc
            )
        await self.db.commit()

    async def _handle_subscription_deletion(
        self, data: dict
    ) -> None:
        stripe_id = data.get("id")
        result = await self.db.execute(
            select(Subscription).where(
                Subscription.stripe_subscription_id == stripe_id
            )
        )
        subscription = result.scalar_one_or_none()
        if not subscription:
            return
        subscription.status = SubscriptionStatus.cancelled
        subscription.cancelled_at = datetime.now(timezone.utc)
        await self.db.commit()

    async def _handle_invoice_paid(self, data: dict) -> None:
        subscription_id = data.get("subscription")
        if not subscription_id:
            return
        result = await self.db.execute(
            select(Subscription).where(
                Subscription.stripe_subscription_id == subscription_id
            )
        )
        subscription = result.scalar_one_or_none()
        if not subscription:
            return

        amount_paid = Decimal(
            str(data.get("amount_paid", 0) / 100)
        )

        wallet_result = await self.db.execute(
            select(Wallet).where(
                Wallet.user_id == subscription.creator_id
            )
        )
        wallet = wallet_result.scalar_one_or_none()
        if wallet:
            platform_fee = (
                amount_paid
                * Decimal(str(settings.PLATFORM_FEE_PERCENTAGE))
            ).quantize(Decimal("0.01"))
            creator_earnings = (
                amount_paid - platform_fee
            ).quantize(Decimal("0.01"))

            wallet.balance += creator_earnings
            wallet.lifetime_earnings += creator_earnings

        subscription.current_period_end = datetime.fromtimestamp(
            data.get("period_end", 0), tz=timezone.utc
        ) if data.get("period_end") else subscription.current_period_end
        await self.db.commit()

    async def _handle_invoice_failed(
        self, data: dict
    ) -> None:
        subscription_id = data.get("subscription")
        if not subscription_id:
            return
        result = await self.db.execute(
            select(Subscription).where(
                Subscription.stripe_subscription_id == subscription_id
            )
        )
        subscription = result.scalar_one_or_none()
        if not subscription:
            return
        subscription.status = SubscriptionStatus.past_due
        await self.db.commit()

    async def get_subscription_revenue(
        self,
        creator_id: str,
        period: str = "month",
    ) -> dict[str, Any]:
        now = datetime.now(timezone.utc)
        if period == "day":
            start_date = now - timedelta(days=1)
        elif period == "week":
            start_date = now - timedelta(weeks=1)
        elif period == "month":
            start_date = now - timedelta(days=30)
        elif period == "year":
            start_date = now - timedelta(days=365)
        else:
            start_date = now - timedelta(days=30)

        result = await self.db.execute(
            select(Subscription).where(
                and_(
                    Subscription.creator_id == creator_id,
                    Subscription.created_at >= start_date,
                    Subscription.status == SubscriptionStatus.active,
                )
            )
        )
        subscriptions = result.scalars().all()

        total_revenue = sum(
            (sub.price for sub in subscriptions), Decimal("0")
        )
        subscriber_count = len(subscriptions)
        tier_breakdown: dict[str, int] = {}
        for sub in subscriptions:
            tier_breakdown[sub.tier.value] = (
                tier_breakdown.get(sub.tier.value, 0) + 1
            )

        platform_fee_total = (
            total_revenue
            * Decimal(str(settings.PLATFORM_FEE_PERCENTAGE))
        ).quantize(Decimal("0.01"))
        creator_net = (
            total_revenue - platform_fee_total
        ).quantize(Decimal("0.01"))

        return {
            "creator_id": creator_id,
            "period": period,
            "total_revenue": str(total_revenue),
            "subscriber_count": subscriber_count,
            "tier_breakdown": tier_breakdown,
            "platform_fees": str(platform_fee_total),
            "net_revenue": str(creator_net),
            "average_revenue_per_subscriber": str(
                (total_revenue / subscriber_count).quantize(Decimal("0.01"))
                if subscriber_count > 0
                else "0.00"
            ),
        }
