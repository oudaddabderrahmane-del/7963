from celery import Celery
from celery.schedules import crontab
import asyncio
import logging
from decimal import Decimal
from datetime import datetime, timezone, timedelta
import uuid

from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy import select, and_

from app.config import settings
from app.models.payments import (
    Payout,
    PayoutStatus,
    PayoutMethod,
    Subscription,
    SubscriptionStatus,
    Transaction,
    TransactionType,
    TransactionStatus,
    Wallet,
)
from app.services.payout_service import PayoutService
from app.services.subscription_service import SubscriptionService

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

celery_app = Celery(
    "payment_worker",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL,
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    beat_schedule={
        "process-pending-payouts": {
            "task": "app.workers.payment_worker.process_pending_payouts",
            "schedule": crontab(minute="*/15"),
        },
        "process-subscription-renewals": {
            "task": "app.workers.payment_worker.process_subscription_renewals",
            "schedule": crontab(hour="*/6"),
        },
        "sync-stripe-data": {
            "task": "app.workers.payment_worker.sync_stripe_data",
            "schedule": crontab(hour="*/1"),
        },
        "calculate-daily-revenue": {
            "task": "app.workers.payment_worker.calculate_daily_revenue",
            "schedule": crontab(hour="0", minute="30"),
        },
        "send-payment-notifications": {
            "task": "app.workers.payment_worker.send_payment_notifications",
            "schedule": crontab(hour="*/2"),
        },
    },
)


def get_async_session():
    engine = create_async_engine(
        settings.DATABASE_URL,
        echo=False,
        pool_size=5,
        max_overflow=5,
    )
    session_maker = async_sessionmaker(
        engine, class_=AsyncSession, expire_on_commit=False
    )
    return engine, session_maker


def run_async(coro):
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        return loop.run_until_complete(coro)
    finally:
        loop.close()


@celery_app.task
def process_pending_payouts():
    logger.info("Starting to process pending payouts...")
    engine, session_maker = get_async_session()

    async def _process():
        async with session_maker() as session:
            service = PayoutService(session)
            payouts = await service.get_pending_payouts()
            processed_count = 0
            failed_count = 0

            for payout in payouts:
                try:
                    await service.process_payout(payout.id)
                    processed_count += 1
                    logger.info(
                        f"Processed payout {payout.id}"
                    )
                except ValueError as e:
                    failed_count += 1
                    logger.error(
                        f"Failed to process payout {payout.id}: {e}"
                    )

            return {
                "total": len(payouts),
                "processed": processed_count,
                "failed": failed_count,
            }

    result = run_async(_process())
    logger.info(
        f"Payout processing complete: {result}"
    )
    engine.dispose()
    return result


@celery_app.task
def process_subscription_renewals():
    logger.info(
        "Starting subscription renewal processing..."
    )
    engine, session_maker = get_async_session()

    async def _process():
        async with session_maker() as session:
            now = datetime.now(timezone.utc)
            result = await session.execute(
                select(Subscription).where(
                    and_(
                        Subscription.status == SubscriptionStatus.active,
                        Subscription.current_period_end <= now,
                    )
                )
            )
            subscriptions = result.scalars().all()
            renewed = 0
            failed = 0

            for sub in subscriptions:
                try:
                    sub.current_period_start = now
                    sub.current_period_end = now + timedelta(days=30)

                    wallet_result = await session.execute(
                        select(Wallet).where(
                            Wallet.user_id == sub.creator_id
                        )
                    )
                    wallet = wallet_result.scalar_one_or_none()
                    if wallet:
                        platform_fee = (
                            sub.price
                            * Decimal(
                                str(settings.PLATFORM_FEE_PERCENTAGE)
                            )
                        ).quantize(Decimal("0.01"))
                        creator_earnings = (
                            sub.price - platform_fee
                        ).quantize(Decimal("0.01"))

                        wallet.balance += creator_earnings
                        wallet.lifetime_earnings += creator_earnings

                    renewed += 1
                except Exception as e:
                    failed += 1
                    logger.error(
                        f"Failed to renew subscription {sub.id}: {e}"
                    )

            await session.commit()
            return {
                "total": len(subscriptions),
                "renewed": renewed,
                "failed": failed,
            }

    result = run_async(_process())
    logger.info(
        f"Subscription renewal complete: {result}"
    )
    engine.dispose()
    return result


@celery_app.task
def sync_stripe_data():
    logger.info("Starting Stripe data sync...")
    engine, session_maker = get_async_session()

    async def _process():
        async with session_maker() as session:
            result = await session.execute(
                select(Subscription).where(
                    Subscription.stripe_subscription_id.isnot(None)
                )
            )
            subscriptions = result.scalars().all()

            import stripe

            stripe.api_key = settings.STRIPE_SECRET_KEY
            synced = 0
            failed = 0

            for sub in subscriptions:
                try:
                    stripe_sub = stripe.Subscription.retrieve(
                        sub.stripe_subscription_id
                    )
                    status_map = {
                        "active": SubscriptionStatus.active,
                        "past_due": SubscriptionStatus.past_due,
                        "unpaid": SubscriptionStatus.unpaid,
                        "canceled": SubscriptionStatus.cancelled,
                        "trialing": SubscriptionStatus.trialing,
                    }
                    new_status = status_map.get(
                        stripe_sub.get("status")
                    )
                    if new_status:
                        sub.status = new_status
                    if stripe_sub.get("current_period_start"):
                        sub.current_period_start = (
                            datetime.fromtimestamp(
                                stripe_sub["current_period_start"],
                                tz=timezone.utc,
                            )
                        )
                    if stripe_sub.get("current_period_end"):
                        sub.current_period_end = (
                            datetime.fromtimestamp(
                                stripe_sub["current_period_end"],
                                tz=timezone.utc,
                            )
                        )
                    synced += 1
                except Exception as e:
                    failed += 1
                    logger.error(
                        f"Failed to sync subscription {sub.id}: {e}"
                    )

            await session.commit()
            return {
                "total": len(subscriptions),
                "synced": synced,
                "failed": failed,
            }

    result = run_async(_process())
    logger.info(f"Stripe sync complete: {result}")
    engine.dispose()
    return result


@celery_app.task
def calculate_daily_revenue():
    logger.info(
        "Starting daily revenue calculation..."
    )
    engine, session_maker = get_async_session()

    async def _process():
        async with session_maker() as session:
            yesterday = datetime.now(timezone.utc) - timedelta(days=1)
            start_of_day = yesterday.replace(
                hour=0, minute=0, second=0, microsecond=0
            )
            end_of_day = yesterday.replace(
                hour=23, minute=59, second=59, microsecond=999999
            )

            result = await session.execute(
                select(Wallet)
            )
            wallets = result.scalars().all()
            revenue_data = []

            for wallet in wallets:
                txn_result = await session.execute(
                    select(Transaction).where(
                        and_(
                            Transaction.wallet_id == wallet.id,
                            Transaction.status
                            == TransactionStatus.completed,
                            Transaction.created_at
                            >= start_of_day,
                            Transaction.created_at <= end_of_day,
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
                    )
                )
                transactions = txn_result.scalars().all()

                if transactions:
                    total_revenue = sum(
                        (t.net_amount for t in transactions),
                        Decimal("0"),
                    )
                    total_fees = sum(
                        (t.fee for t in transactions),
                        Decimal("0"),
                    )
                    revenue_data.append({
                        "wallet_id": str(wallet.id),
                        "user_id": wallet.user_id,
                        "date": start_of_day.strftime("%Y-%m-%d"),
                        "total_revenue": str(total_revenue),
                        "total_fees": str(total_fees),
                        "transaction_count": len(transactions),
                    })

            return {
                "date": start_of_day.strftime("%Y-%m-%d"),
                "wallets_processed": len(revenue_data),
                "revenue_data": revenue_data,
            }

    result = run_async(_process())
    logger.info(
        f"Daily revenue calculation complete: {result['date']} - "
        f"{result['wallets_processed']} wallets"
    )
    engine.dispose()
    return result


@celery_app.task
def send_payment_notifications():
    logger.info(
        "Starting payment notification dispatch..."
    )
    engine, session_maker = get_async_session()

    async def _process():
        async with session_maker() as session:
            now = datetime.now(timezone.utc)
            cutoff = now - timedelta(hours=1)

            result = await session.execute(
                select(Transaction).where(
                    and_(
                        Transaction.created_at >= cutoff,
                        Transaction.status == TransactionStatus.completed,
                    )
                )
            )
            transactions = result.scalars().all()

            notifications = []
            for txn in transactions:
                wallet_result = await session.execute(
                    select(Wallet).where(
                        Wallet.id == txn.wallet_id
                    )
                )
                wallet = wallet_result.scalar_one_or_none()
                if wallet:
                    notifications.append({
                        "user_id": wallet.user_id,
                        "type": txn.type.value,
                        "amount": str(txn.net_amount),
                        "currency": txn.currency,
                        "description": txn.description,
                        "timestamp": txn.created_at.isoformat()
                        if txn.created_at
                        else None,
                    })

            pending_result = await session.execute(
                select(Payout).where(
                    and_(
                        Payout.status == PayoutStatus.completed,
                        Payout.completed_at >= cutoff,
                    )
                )
            )
            payouts = pending_result.scalars().all()

            for payout in payouts:
                notifications.append({
                    "user_id": payout.user_id,
                    "type": "payout_completed",
                    "amount": str(payout.net_amount),
                    "currency": payout.currency,
                    "description": f"Payout of {payout.net_amount} {payout.currency} completed",
                    "timestamp": payout.completed_at.isoformat()
                    if payout.completed_at
                    else None,
                })

            return {
                "notifications_count": len(notifications),
                "notifications": notifications,
            }

    result = run_async(_process())
    logger.info(
        f"Payment notifications dispatched: {result['notifications_count']}"
    )
    engine.dispose()
    return result
