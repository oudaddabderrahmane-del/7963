from decimal import Decimal
from typing import Optional, Any
import uuid
import json
import hmac
import hashlib

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Request,
    Header,
    Query,
    Body,
)
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.services.wallet_service import WalletService
from app.services.payout_service import PayoutService
from app.services.subscription_service import SubscriptionService
from app.services.donation_service import DonationService
from app.services.revenue_service import RevenueService
from app.services.stripe_service import StripeService
from app.models.payments import PayoutMethod, SubscriptionTier

router = APIRouter(prefix="/api/v1/payments")


async def get_db() -> AsyncSession:
    from app.main import get_db_session

    async for session in get_db_session():
        yield session


def wallet_service(db: AsyncSession = Depends(get_db)):
    return WalletService(db)


def payout_service(db: AsyncSession = Depends(get_db)):
    return PayoutService(db)


def subscription_service(db: AsyncSession = Depends(get_db)):
    return SubscriptionService(db)


def donation_service(db: AsyncSession = Depends(get_db)):
    return DonationService(db)


def revenue_service(db: AsyncSession = Depends(get_db)):
    return RevenueService(db)


stripe_service = StripeService()


@router.get("/wallet/{user_id}")
async def get_wallet(
    user_id: str,
    service: WalletService = Depends(wallet_service),
):
    wallet = await service.get_or_create_wallet(user_id)
    if not wallet:
        raise HTTPException(status_code=404, detail="Wallet not found")
    return {
        "id": str(wallet.id),
        "user_id": wallet.user_id,
        "balance": str(wallet.balance),
        "pending_balance": str(wallet.pending_balance),
        "lifetime_earnings": str(wallet.lifetime_earnings),
        "currency": wallet.currency,
        "stripe_account_id": wallet.stripe_account_id,
        "paypal_email": wallet.paypal_email,
        "crypto_wallet_address": wallet.crypto_wallet_address,
        "auto_withdraw_threshold": str(wallet.auto_withdraw_threshold)
        if wallet.auto_withdraw_threshold
        else None,
        "created_at": wallet.created_at.isoformat()
        if wallet.created_at
        else None,
        "updated_at": wallet.updated_at.isoformat()
        if wallet.updated_at
        else None,
    }


@router.get("/wallet/{user_id}/transactions")
async def get_transactions(
    user_id: str,
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    type: Optional[str] = Query(None),
    service: WalletService = Depends(wallet_service),
):
    wallet = await service.get_or_create_wallet(user_id)
    if not wallet:
        raise HTTPException(status_code=404, detail="Wallet not found")
    transactions = await service.get_transactions(
        wallet.id, limit, offset, type
    )
    return [
        {
            "id": str(t.id),
            "type": t.type.value,
            "amount": str(t.amount),
            "fee": str(t.fee),
            "net_amount": str(t.net_amount),
            "currency": t.currency,
            "status": t.status.value,
            "description": t.description,
            "reference_type": t.reference_type,
            "reference_id": t.reference_id,
            "payment_method": t.payment_method.value
            if t.payment_method
            else None,
            "created_at": t.created_at.isoformat()
            if t.created_at
            else None,
        }
        for t in transactions
    ]


@router.get("/wallet/{user_id}/transactions/{transaction_id}")
async def get_transaction(
    user_id: str,
    transaction_id: uuid.UUID,
    service: WalletService = Depends(wallet_service),
):
    transaction = await service.get_transaction(transaction_id)
    if not transaction:
        raise HTTPException(
            status_code=404, detail="Transaction not found"
        )
    return {
        "id": str(transaction.id),
        "wallet_id": str(transaction.wallet_id),
        "type": transaction.type.value,
        "amount": str(transaction.amount),
        "fee": str(transaction.fee),
        "net_amount": str(transaction.net_amount),
        "currency": transaction.currency,
        "status": transaction.status.value,
        "description": transaction.description,
        "reference_type": transaction.reference_type,
        "reference_id": transaction.reference_id,
        "payment_method": transaction.payment_method.value
        if transaction.payment_method
        else None,
        "stripe_payment_intent_id": transaction.stripe_payment_intent_id,
        "paypal_payment_id": transaction.paypal_payment_id,
        "metadata": transaction.metadata,
        "created_at": transaction.created_at.isoformat()
        if transaction.created_at
        else None,
    }


@router.post("/payouts/request")
async def request_payout(
    payload: dict = Body(...),
    service: PayoutService = Depends(payout_service),
):
    user_id = payload.get("user_id")
    amount = Decimal(str(payload.get("amount", "0")))
    method_str = payload.get("method", "stripe")
    method_details = payload.get("method_details", {})

    if not user_id or amount <= 0:
        raise HTTPException(
            status_code=400, detail="Invalid payout request"
        )

    try:
        method = PayoutMethod(method_str)
    except ValueError:
        raise HTTPException(
            status_code=400, detail=f"Invalid payout method: {method_str}"
        )

    try:
        payout = await service.request_payout(
            user_id, amount, method, method_details
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    return {
        "id": str(payout.id),
        "user_id": payout.user_id,
        "amount": str(payout.amount),
        "fee": str(payout.fee),
        "net_amount": str(payout.net_amount),
        "currency": payout.currency,
        "status": payout.status.value,
        "payout_method": payout.payout_method.value,
        "requested_at": payout.requested_at.isoformat()
        if payout.requested_at
        else None,
    }


@router.post("/payouts/{payout_id}/cancel")
async def cancel_payout(
    payout_id: uuid.UUID,
    service: PayoutService = Depends(payout_service),
):
    try:
        payout = await service.cancel_payout(payout_id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    return {
        "id": str(payout.id),
        "status": payout.status.value,
    }


@router.get("/payouts/{user_id}/history")
async def payout_history(
    user_id: str,
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    service: PayoutService = Depends(payout_service),
):
    payouts = await service.get_payout_history(user_id, limit, offset)
    return [
        {
            "id": str(p.id),
            "amount": str(p.amount),
            "fee": str(p.fee),
            "net_amount": str(p.net_amount),
            "currency": p.currency,
            "status": p.status.value,
            "payout_method": p.payout_method.value,
            "requested_at": p.requested_at.isoformat()
            if p.requested_at
            else None,
            "processed_at": p.processed_at.isoformat()
            if p.processed_at
            else None,
            "completed_at": p.completed_at.isoformat()
            if p.completed_at
            else None,
        }
        for p in payouts
    ]


@router.post("/subscriptions")
async def create_subscription(
    payload: dict = Body(...),
    service: SubscriptionService = Depends(subscription_service),
):
    user_id = payload.get("user_id")
    creator_id = payload.get("creator_id")
    tier_str = payload.get("tier", "fan")
    stripe_price_id = payload.get("stripe_price_id")

    if not user_id or not creator_id:
        raise HTTPException(
            status_code=400,
            detail="user_id and creator_id are required",
        )

    try:
        tier = SubscriptionTier(tier_str)
    except ValueError:
        raise HTTPException(
            status_code=400, detail=f"Invalid tier: {tier_str}"
        )

    try:
        subscription = await service.create_subscription(
            user_id, creator_id, tier, stripe_price_id
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    return {
        "id": str(subscription.id),
        "user_id": subscription.user_id,
        "creator_id": subscription.creator_id,
        "tier": subscription.tier.value,
        "price": str(subscription.price),
        "status": subscription.status.value,
        "current_period_start": subscription.current_period_start.isoformat()
        if subscription.current_period_start
        else None,
        "current_period_end": subscription.current_period_end.isoformat()
        if subscription.current_period_end
        else None,
    }


@router.post("/subscriptions/{subscription_id}/cancel")
async def cancel_subscription(
    subscription_id: uuid.UUID,
    service: SubscriptionService = Depends(subscription_service),
):
    try:
        subscription = await service.cancel_subscription(subscription_id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    return {
        "id": str(subscription.id),
        "status": subscription.status.value,
        "cancelled_at": subscription.cancelled_at.isoformat()
        if subscription.cancelled_at
        else None,
    }


@router.get("/subscriptions/{user_id}")
async def get_subscriptions(
    user_id: str,
    service: SubscriptionService = Depends(subscription_service),
):
    subscriptions = await service.get_subscriptions(user_id)
    return [
        {
            "id": str(s.id),
            "creator_id": s.creator_id,
            "tier": s.tier.value,
            "price": str(s.price),
            "status": s.status.value,
            "current_period_end": s.current_period_end.isoformat()
            if s.current_period_end
            else None,
            "created_at": s.created_at.isoformat()
            if s.created_at
            else None,
        }
        for s in subscriptions
    ]


@router.get("/subscriptions/creator/{creator_id}")
async def get_subscribers(
    creator_id: str,
    service: SubscriptionService = Depends(subscription_service),
):
    subscribers = await service.get_subscribers(creator_id)
    return [
        {
            "id": str(s.id),
            "user_id": s.user_id,
            "tier": s.tier.value,
            "price": str(s.price),
            "status": s.status.value,
            "current_period_end": s.current_period_end.isoformat()
            if s.current_period_end
            else None,
            "created_at": s.created_at.isoformat()
            if s.created_at
            else None,
        }
        for s in subscribers
    ]


@router.get("/subscriptions/check/{user_id}/{creator_id}")
async def check_subscription(
    user_id: str,
    creator_id: str,
    service: SubscriptionService = Depends(subscription_service),
):
    result = await service.check_subscription(user_id, creator_id)
    if result is None:
        return {"active": False}
    return result


@router.post("/donations")
async def send_donation(
    payload: dict = Body(...),
    service: DonationService = Depends(donation_service),
):
    sender_id = payload.get("sender_id")
    receiver_id = payload.get("receiver_id")
    stream_id = payload.get("stream_id")
    amount = Decimal(str(payload.get("amount", "0")))
    message = payload.get("message")
    is_anonymous = payload.get("is_anonymous", False)

    if not sender_id or not receiver_id:
        raise HTTPException(
            status_code=400,
            detail="sender_id and receiver_id are required",
        )

    try:
        donation = await service.send_donation(
            sender_id, receiver_id, stream_id, amount, message, is_anonymous
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    return {
        "id": str(donation.id),
        "sender_id": donation.sender_id,
        "receiver_id": donation.receiver_id,
        "stream_id": donation.stream_id,
        "amount": str(donation.amount),
        "currency": donation.currency,
        "message": donation.message,
        "is_anonymous": donation.is_anonymous,
        "created_at": donation.created_at.isoformat()
        if donation.created_at
        else None,
    }


@router.post("/super-chats")
async def send_super_chat(
    payload: dict = Body(...),
    service: DonationService = Depends(donation_service),
):
    user_id = payload.get("user_id")
    stream_id = payload.get("stream_id")
    amount = Decimal(str(payload.get("amount", "0")))
    message = payload.get("message")
    color = payload.get("color", "#FFD700")
    duration_minutes = payload.get("duration_minutes", 5)

    if not user_id or not stream_id:
        raise HTTPException(
            status_code=400,
            detail="user_id and stream_id are required",
        )

    try:
        super_chat = await service.send_super_chat(
            user_id, stream_id, amount, message, color, duration_minutes
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    return {
        "id": str(super_chat.id),
        "user_id": super_chat.user_id,
        "stream_id": super_chat.stream_id,
        "amount": str(super_chat.amount),
        "currency": super_chat.currency,
        "message": super_chat.message,
        "color": super_chat.color,
        "highlighted": super_chat.highlighted,
        "duration_minutes": super_chat.duration_minutes,
        "created_at": super_chat.created_at.isoformat()
        if super_chat.created_at
        else None,
    }


@router.get("/revenue/{user_id}")
async def get_revenue(
    user_id: str,
    period: str = Query("month"),
    service: RevenueService = Depends(revenue_service),
):
    return await service.calculate_revenue(user_id, period)


@router.get("/revenue/{user_id}/history")
async def get_revenue_history(
    user_id: str,
    period: str = Query("month"),
    service: RevenueService = Depends(revenue_service),
):
    return await service.get_revenue_history(user_id, period)


@router.post("/webhook/stripe")
async def stripe_webhook(
    request: Request,
    stripe_signature: str = Header(None, alias="stripe-signature"),
):
    payload = await request.body()
    if not stripe_signature:
        raise HTTPException(
            status_code=400, detail="Missing stripe-signature header"
        )

    event = await stripe_service.verify_webhook(payload, stripe_signature)
    if event is None:
        raise HTTPException(
            status_code=400, detail="Invalid webhook signature"
        )

    result = await stripe_service.handle_webhook_event(event)
    return result


@router.post("/webhook/paypal")
async def paypal_webhook(
    request: Request,
):
    payload = await request.json()
    event_type = payload.get("event_type", "")

    webhook_id = settings.PAYPAL_CLIENT_ID
    transmission_id = request.headers.get(
        "paypal-transmission-id", ""
    )
    transmission_time = request.headers.get(
        "paypal-transmission-time", ""
    )
    cert_url = request.headers.get("paypal-cert-url", "")
    auth_algo = request.headers.get("paypal-auth-algo", "")
    transmission_sig = request.headers.get(
        "paypal-transmission-sig", ""
    )

    expected_sig = hmac.new(
        settings.PAYPAL_CLIENT_SECRET.encode(),
        f"{transmission_id}|{transmission_time}|{webhook_id}|{json.dumps(payload)}".encode(),
        hashlib.sha256,
    ).hexdigest()

    if transmission_sig != expected_sig:
        raise HTTPException(
            status_code=400, detail="Invalid PayPal webhook signature"
        )

    handlers = {
        "PAYMENT.SALE.COMPLETED": _handle_paypal_sale_completed,
        "BILLING.SUBSCRIPTION.CANCELLED": _handle_paypal_subscription_cancelled,
        "PAYMENT.PAYOUTSBATCH.SUCCESS": _handle_paypal_payout_success,
        "PAYMENT.PAYOUTSBATCH.DENIED": _handle_paypal_payout_denied,
    }

    handler = handlers.get(event_type)
    if handler:
        return await handler(payload)

    return {"status": "unhandled", "type": event_type}


async def _handle_paypal_sale_completed(payload: dict) -> dict:
    return {
        "status": "processed",
        "type": "PAYMENT.SALE.COMPLETED",
        "sale_id": payload.get("resource", {}).get("id"),
    }


async def _handle_paypal_subscription_cancelled(
    payload: dict,
) -> dict:
    return {
        "status": "processed",
        "type": "BILLING.SUBSCRIPTION.CANCELLED",
        "agreement_id": payload.get("resource", {}).get("id"),
    }


async def _handle_paypal_payout_success(payload: dict) -> dict:
    return {
        "status": "processed",
        "type": "PAYMENT.PAYOUTSBATCH.SUCCESS",
        "batch_id": payload.get("resource", {}).get("batch_header", {}).get("payout_batch_id"),
    }


async def _handle_paypal_payout_denied(payload: dict) -> dict:
    return {
        "status": "processed",
        "type": "PAYMENT.PAYOUTSBATCH.DENIED",
        "batch_id": payload.get("resource", {}).get("batch_header", {}).get("payout_batch_id"),
    }


@router.post("/payment-intent")
async def create_payment_intent(
    payload: dict = Body(...),
):
    amount = Decimal(str(payload.get("amount", "0")))
    currency = payload.get("currency", "usd")
    metadata = payload.get("metadata", {})

    if amount <= 0:
        raise HTTPException(
            status_code=400, detail="Amount must be positive"
        )

    try:
        result = await stripe_service.create_payment_intent(
            amount, currency, metadata
        )
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Payment intent creation failed: {e}"
        )

    return result
