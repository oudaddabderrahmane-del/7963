from decimal import Decimal
from typing import Optional, Any
from datetime import datetime, timezone, timedelta

from sqlalchemy import select, and_, func, case
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.payments import (
    Wallet,
    Transaction,
    TransactionType,
    TransactionStatus,
    Subscription,
    SubscriptionStatus,
    Donation,
)


class RevenueService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def calculate_revenue(
        self, user_id: str, period: str = "month"
    ) -> dict[str, Any]:
        start_date = self._get_period_start(period)
        wallet = await self._get_wallet(user_id)
        if not wallet:
            return self._empty_revenue_response(user_id, period)

        transactions = await self._get_transactions_since(
            wallet.id, start_date
        )

        total_revenue = Decimal("0")
        breakdown: dict[str, str] = {}

        for txn in transactions:
            if txn.type in (
                TransactionType.payment,
                TransactionType.revenue_share,
                TransactionType.donation,
                TransactionType.super_chat,
                TransactionType.sponsorship,
                TransactionType.affiliate,
                TransactionType.ad_revenue,
                TransactionType.subscription,
            ):
                total_revenue += txn.net_amount
                key = txn.type.value
                current = Decimal(breakdown.get(key, "0"))
                breakdown[key] = str(current + txn.net_amount)

        platform_fees = sum(
            (txn.fee for txn in transactions), Decimal("0")
        )

        return {
            "user_id": user_id,
            "period": period,
            "total_revenue": str(total_revenue.quantize(Decimal("0.01"))),
            "breakdown": breakdown,
            "platform_fees": str(platform_fees.quantize(Decimal("0.01"))),
            "net_revenue": str(
                (total_revenue - platform_fees).quantize(Decimal("0.01"))
            ),
            "transaction_count": len(transactions),
        }

    async def calculate_rpm(
        self, user_id: str, period: str = "month"
    ) -> dict[str, Any]:
        revenue_data = await self.calculate_revenue(user_id, period)
        total_revenue = Decimal(revenue_data["total_revenue"])

        views = await self._get_views_count(user_id, period)
        rpm = Decimal("0")
        if views > 0:
            rpm = (total_revenue / Decimal(str(views)) * Decimal("1000")).quantize(
                Decimal("0.01")
            )

        return {
            "user_id": user_id,
            "period": period,
            "total_revenue": revenue_data["total_revenue"],
            "views": views,
            "rpm": str(rpm),
        }

    async def calculate_cpm(
        self, user_id: str, period: str = "month"
    ) -> dict[str, Any]:
        revenue_data = await self.calculate_revenue(user_id, period)

        cost = Decimal("0")
        wallet = await self._get_wallet(user_id)
        if wallet:
            start_date = self._get_period_start(period)
            result = await self.db.execute(
                select(func.coalesce(func.sum(Transaction.amount), 0)).where(
                    and_(
                        Transaction.wallet_id == wallet.id,
                        Transaction.type == TransactionType.withdraw,
                        Transaction.status == TransactionStatus.completed,
                        Transaction.created_at >= start_date,
                    )
                )
            )
            cost = Decimal(str(result.scalar() or "0"))

        views = await self._get_views_count(user_id, period)
        cpm = Decimal("0")
        if views > 0:
            cpm = (cost / Decimal(str(views)) * Decimal("1000")).quantize(
                Decimal("0.01")
            )

        return {
            "user_id": user_id,
            "period": period,
            "cost": str(cost.quantize(Decimal("0.01"))),
            "views": views,
            "cpm": str(cpm),
        }

    async def get_revenue_history(
        self, user_id: str, period: str = "month"
    ) -> dict[str, Any]:
        start_date = self._get_period_start(period)
        wallet = await self._get_wallet(user_id)

        if not wallet:
            return {
                "user_id": user_id,
                "period": period,
                "history": [],
            }

        transactions = await self._get_transactions_since(
            wallet.id, start_date
        )

        daily_revenue: dict[str, Decimal] = {}
        for txn in transactions:
            day_key = txn.created_at.strftime("%Y-%m-%d")
            if day_key not in daily_revenue:
                daily_revenue[day_key] = Decimal("0")
            daily_revenue[day_key] += txn.net_amount

        history = [
            {
                "date": date,
                "revenue": str(amount.quantize(Decimal("0.01"))),
            }
            for date, amount in sorted(daily_revenue.items())
        ]

        return {
            "user_id": user_id,
            "period": period,
            "history": history,
        }

    async def get_top_revenue_sources(
        self, user_id: str, period: str = "month"
    ) -> dict[str, Any]:
        start_date = self._get_period_start(period)
        wallet = await self._get_wallet(user_id)

        if not wallet:
            return {
                "user_id": user_id,
                "period": period,
                "sources": [],
            }

        result = await self.db.execute(
            select(
                Transaction.type,
                func.sum(Transaction.net_amount).label("total"),
                func.count(Transaction.id).label("count"),
            ).where(
                and_(
                    Transaction.wallet_id == wallet.id,
                    Transaction.created_at >= start_date,
                    Transaction.status == TransactionStatus.completed,
                    Transaction.type.in_([
                        TransactionType.payment,
                        TransactionType.revenue_share,
                        TransactionType.donation,
                        TransactionType.super_chat,
                        TransactionType.sponsorship,
                        TransactionType.affiliate,
                        TransactionType.ad_revenue,
                        TransactionType.subscription,
                    ]),
                )
            ).group_by(Transaction.type).order_by(
                func.sum(Transaction.net_amount).desc()
            )
        )
        rows = result.all()

        sources = [
            {
                "type": row.type.value,
                "total": str(
                    Decimal(str(row.total)).quantize(Decimal("0.01"))
                ),
                "count": row.count,
            }
            for row in rows
        ]

        return {
            "user_id": user_id,
            "period": period,
            "sources": sources,
        }

    async def get_platform_fees(
        self, user_id: str, period: str = "month"
    ) -> dict[str, Any]:
        start_date = self._get_period_start(period)
        wallet = await self._get_wallet(user_id)

        if not wallet:
            return {
                "user_id": user_id,
                "period": period,
                "total_fees": "0.00",
                "fee_breakdown": {},
            }

        result = await self.db.execute(
            select(
                Transaction.type,
                func.sum(Transaction.fee).label("total_fees"),
            ).where(
                and_(
                    Transaction.wallet_id == wallet.id,
                    Transaction.created_at >= start_date,
                    Transaction.status == TransactionStatus.completed,
                )
            ).group_by(Transaction.type)
        )
        rows = result.all()

        total_fees = Decimal("0")
        fee_breakdown: dict[str, str] = {}
        for row in rows:
            fee_total = Decimal(str(row.total_fees))
            total_fees += fee_total
            fee_breakdown[row.type.value] = str(
                fee_total.quantize(Decimal("0.01"))
            )

        return {
            "user_id": user_id,
            "period": period,
            "total_fees": str(total_fees.quantize(Decimal("0.01"))),
            "fee_breakdown": fee_breakdown,
        }

    async def get_estimated_payout(
        self, user_id: str
    ) -> dict[str, Any]:
        wallet = await self._get_wallet(user_id)
        if not wallet:
            return {
                "user_id": user_id,
                "estimated_payout": "0.00",
                "current_balance": "0.00",
                "pending_balance": "0.00",
                "minimum_payout": "10.00",
                "eligible": False,
            }

        available = wallet.balance
        minimum = Decimal("10.00")
        platform_fee = (available * Decimal("0.05")).quantize(
            Decimal("0.01")
        )
        estimated_net = (available - platform_fee).quantize(
            Decimal("0.01")
        )

        return {
            "user_id": user_id,
            "estimated_payout": str(estimated_net),
            "current_balance": str(available),
            "pending_balance": str(wallet.pending_balance),
            "minimum_payout": str(minimum),
            "eligible": available >= minimum,
        }

    async def get_revenue_projections(
        self, user_id: str
    ) -> dict[str, Any]:
        wallet = await self._get_wallet(user_id)
        if not wallet:
            return {
                "user_id": user_id,
                "projections": [],
                "average_daily_revenue": "0.00",
                "projected_monthly": "0.00",
            }

        thirty_days_ago = datetime.now(timezone.utc) - timedelta(days=30)
        transactions = await self._get_transactions_since(
            wallet.id, thirty_days_ago
        )

        revenue_transactions = [
            t
            for t in transactions
            if t.type
            in (
                TransactionType.payment,
                TransactionType.revenue_share,
                TransactionType.donation,
                TransactionType.super_chat,
                TransactionType.sponsorship,
                TransactionType.affiliate,
                TransactionType.ad_revenue,
                TransactionType.subscription,
            )
        ]

        total_30d = sum(
            (t.net_amount for t in revenue_transactions), Decimal("0")
        )
        avg_daily = (
            (total_30d / Decimal("30")).quantize(Decimal("0.01"))
            if total_30d > 0
            else Decimal("0")
        )

        projections = []
        for day_offset in range(1, 31):
            date = (
                datetime.now(timezone.utc) + timedelta(days=day_offset)
            ).strftime("%Y-%m-%d")
            projected = avg_daily * Decimal("1.02")
            projections.append({
                "date": date,
                "projected_revenue": str(projected.quantize(Decimal("0.01"))),
            })

        return {
            "user_id": user_id,
            "projections": projections,
            "average_daily_revenue": str(avg_daily),
            "projected_monthly": str(
                (avg_daily * Decimal("30")).quantize(Decimal("0.01"))
            ),
        }

    async def _get_wallet(
        self, user_id: str
    ) -> Optional[Wallet]:
        result = await self.db.execute(
            select(Wallet).where(Wallet.user_id == user_id)
        )
        return result.scalar_one_or_none()

    async def _get_transactions_since(
        self, wallet_id, start_date: datetime
    ):
        result = await self.db.execute(
            select(Transaction).where(
                and_(
                    Transaction.wallet_id == wallet_id,
                    Transaction.created_at >= start_date,
                    Transaction.status == TransactionStatus.completed,
                )
            ).order_by(Transaction.created_at.asc())
        )
        return result.scalars().all()

    async def _get_views_count(
        self, user_id: str, period: str
    ) -> int:
        return 0

    def _get_period_start(self, period: str) -> datetime:
        now = datetime.now(timezone.utc)
        if period == "day":
            return now - timedelta(days=1)
        elif period == "week":
            return now - timedelta(weeks=1)
        elif period == "month":
            return now - timedelta(days=30)
        elif period == "year":
            return now - timedelta(days=365)
        else:
            return now - timedelta(days=30)

    def _empty_revenue_response(
        self, user_id: str, period: str
    ) -> dict[str, Any]:
        return {
            "user_id": user_id,
            "period": period,
            "total_revenue": "0.00",
            "breakdown": {},
            "platform_fees": "0.00",
            "net_revenue": "0.00",
            "transaction_count": 0,
        }
