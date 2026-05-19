from decimal import Decimal
from typing import Optional, Any
import stripe
import json
import logging

from app.config import settings

logger = logging.getLogger(__name__)


class StripeService:
    def __init__(self):
        stripe.api_key = settings.STRIPE_SECRET_KEY
        self.webhook_secret = settings.STRIPE_WEBHOOK_SECRET

    async def create_payment_intent(
        self,
        amount: Decimal,
        currency: str = "usd",
        metadata: Optional[dict] = None,
    ) -> dict[str, Any]:
        try:
            intent = stripe.PaymentIntent.create(
                amount=int(amount * 100),
                currency=currency.lower(),
                metadata=metadata or {},
            )
            return {
                "client_secret": intent.client_secret,
                "payment_intent_id": intent.id,
                "amount": intent.amount / 100,
                "currency": intent.currency,
                "status": intent.status,
            }
        except stripe.error.StripeError as e:
            logger.error(f"Stripe create payment intent error: {e}")
            raise

    async def create_stripe_account(
        self, user_id: str, email: str
    ) -> dict[str, Any]:
        try:
            account = stripe.Account.create(
                type="express",
                email=email,
                metadata={"user_id": user_id},
                capabilities={
                    "card_payments": {"requested": True},
                    "transfers": {"requested": True},
                },
            )
            account_link = stripe.AccountLink.create(
                account=account.id,
                refresh_url="https://example.com/reauth",
                return_url="https://example.com/return",
                type="account_onboarding",
            )
            return {
                "account_id": account.id,
                "onboarding_url": account_link.url,
            }
        except stripe.error.StripeError as e:
            logger.error(f"Stripe create account error: {e}")
            raise

    async def create_transfer(
        self,
        amount: Decimal,
        destination_stripe_account_id: str,
        currency: str = "usd",
        metadata: Optional[dict] = None,
    ) -> dict[str, Any]:
        try:
            transfer = stripe.Transfer.create(
                amount=int(amount * 100),
                currency=currency.lower(),
                destination=destination_stripe_account_id,
                metadata=metadata or {},
            )
            return {
                "transfer_id": transfer.id,
                "amount": transfer.amount / 100,
                "currency": transfer.currency,
                "status": transfer.status,
                "destination": transfer.destination,
            }
        except stripe.error.StripeError as e:
            logger.error(f"Stripe transfer error: {e}")
            raise

    async def process_refund(
        self,
        payment_intent_id: str,
        amount: Optional[Decimal] = None,
    ) -> dict[str, Any]:
        try:
            refund_params = {"payment_intent": payment_intent_id}
            if amount is not None:
                refund_params["amount"] = int(amount * 100)
            refund = stripe.Refund.create(**refund_params)
            return {
                "refund_id": refund.id,
                "amount": refund.amount / 100,
                "currency": refund.currency,
                "status": refund.status,
                "payment_intent": refund.payment_intent,
            }
        except stripe.error.StripeError as e:
            logger.error(f"Stripe refund error: {e}")
            raise

    async def verify_webhook(
        self, payload: bytes, sig_header: str
    ) -> Optional[dict[str, Any]]:
        try:
            event = stripe.Webhook.construct_event(
                payload, sig_header, self.webhook_secret
            )
            return event
        except stripe.error.SignatureVerificationError as e:
            logger.error(f"Stripe webhook verification error: {e}")
            return None
        except ValueError as e:
            logger.error(f"Stripe webhook payload error: {e}")
            return None

    async def handle_webhook_event(
        self, event: dict[str, Any]
    ) -> dict[str, Any]:
        event_type = event.get("type", "")
        handlers = {
            "payment_intent.succeeded": self._handle_payment_succeeded,
            "payment_intent.payment_failed": self._handle_payment_failed,
            "checkout.session.completed": self._handle_checkout_completed,
            "customer.subscription.created": self._handle_subscription_created,
            "customer.subscription.updated": self._handle_subscription_updated,
            "customer.subscription.deleted": self._handle_subscription_deleted,
            "invoice.payment_succeeded": self._handle_invoice_payment_succeeded,
            "invoice.payment_failed": self._handle_invoice_payment_failed,
        }
        handler = handlers.get(event_type)
        if handler:
            return await handler(event)
        logger.info(f"Unhandled Stripe event type: {event_type}")
        return {"status": "unhandled", "type": event_type}

    async def create_checkout_session(
        self,
        price_id: str,
        success_url: str,
        cancel_url: str,
        customer_email: Optional[str] = None,
        metadata: Optional[dict] = None,
    ) -> dict[str, Any]:
        try:
            session_params = {
                "mode": "subscription",
                "line_items": [
                    {"price": price_id, "quantity": 1}
                ],
                "success_url": success_url,
                "cancel_url": cancel_url,
                "metadata": metadata or {},
            }
            if customer_email:
                session_params["customer_email"] = customer_email
            session = stripe.checkout.Session.create(**session_params)
            return {
                "session_id": session.id,
                "url": session.url,
                "mode": session.mode,
                "status": session.status,
            }
        except stripe.error.StripeError as e:
            logger.error(f"Stripe checkout session error: {e}")
            raise

    async def _handle_payment_succeeded(
        self, event: dict[str, Any]
    ) -> dict[str, Any]:
        payment_intent = event["data"]["object"]
        return {
            "status": "processed",
            "type": "payment_intent.succeeded",
            "payment_intent_id": payment_intent["id"],
        }

    async def _handle_payment_failed(
        self, event: dict[str, Any]
    ) -> dict[str, Any]:
        payment_intent = event["data"]["object"]
        return {
            "status": "processed",
            "type": "payment_intent.payment_failed",
            "payment_intent_id": payment_intent["id"],
            "failure_reason": payment_intent.get(
                "last_payment_error", {}
            ).get("message"),
        }

    async def _handle_checkout_completed(
        self, event: dict[str, Any]
    ) -> dict[str, Any]:
        session = event["data"]["object"]
        return {
            "status": "processed",
            "type": "checkout.session.completed",
            "session_id": session["id"],
            "customer_id": session.get("customer"),
            "subscription_id": session.get("subscription"),
        }

    async def _handle_subscription_created(
        self, event: dict[str, Any]
    ) -> dict[str, Any]:
        subscription = event["data"]["object"]
        return {
            "status": "processed",
            "type": "customer.subscription.created",
            "subscription_id": subscription["id"],
            "customer_id": subscription["customer"],
        }

    async def _handle_subscription_updated(
        self, event: dict[str, Any]
    ) -> dict[str, Any]:
        subscription = event["data"]["object"]
        return {
            "status": "processed",
            "type": "customer.subscription.updated",
            "subscription_id": subscription["id"],
            "status": subscription["status"],
        }

    async def _handle_subscription_deleted(
        self, event: dict[str, Any]
    ) -> dict[str, Any]:
        subscription = event["data"]["object"]
        return {
            "status": "processed",
            "type": "customer.subscription.deleted",
            "subscription_id": subscription["id"],
        }

    async def _handle_invoice_payment_succeeded(
        self, event: dict[str, Any]
    ) -> dict[str, Any]:
        invoice = event["data"]["object"]
        return {
            "status": "processed",
            "type": "invoice.payment_succeeded",
            "invoice_id": invoice["id"],
            "subscription_id": invoice.get("subscription"),
            "amount_paid": invoice.get("amount_paid", 0) / 100,
        }

    async def _handle_invoice_payment_failed(
        self, event: dict[str, Any]
    ) -> dict[str, Any]:
        invoice = event["data"]["object"]
        return {
            "status": "processed",
            "type": "invoice.payment_failed",
            "invoice_id": invoice["id"],
            "subscription_id": invoice.get("subscription"),
            "attempt_count": invoice.get("attempt_count"),
            "next_payment_attempt": invoice.get(
                "next_payment_attempt"
            ),
        }
