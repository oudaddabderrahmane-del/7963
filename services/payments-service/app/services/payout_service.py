from decimal import Decimal
from typing import Optional, Any
import uuid
from datetime import datetime, timezone

from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession
import stripe

from app.models.payments import (
    Wallet,
    Payout,
    PayoutStatus,
    PayoutMethod,
    Transaction,
    TransactionType,
    TransactionStatus,
)
from app.config import settings


class PayoutService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.fee_percentage = Decimal(
            str(settings.PLATFORM_FEE_PERCENTAGE)
        )
        self.minimum_payout = Decimal(str(settings.MINIMUM_PAYOUT_USD))

    async def request_payout(
        self,
        user_id: str,
        amount: Decimal,
        method: PayoutMethod,
        method_details: Optional[dict] = None,
    ) -> Payout:
        result = await self.db.execute(
            select(Wallet).where(Wallet.user_id == user_id)
        )
        wallet = result.scalar_one_or_none()
        if wallet is None:
            raise ValueError("Wallet not found")

        if amount < self.minimum_payout:
            raise ValueError(
                f"Minimum payout amount is ${self.minimum_payout}"
            )

        fee = (amount * self.fee_percentage).quantize(Decimal("0.01"))
        net_amount = (amount - fee).quantize(Decimal("0.01"))

        if wallet.balance < amount:
            raise ValueError("Insufficient balance")

        wallet.balance -= amount
        wallet.pending_balance += amount

        payout = Payout(
            id=uuid.uuid4(),
            wallet_id=wallet.id,
            user_id=user_id,
            amount=amount,
            fee=fee,
            net_amount=net_amount,
            currency="USD",
            status=PayoutStatus.pending,
            payout_method=method,
            payout_method_details=method_details or {},
            requested_at=datetime.now(timezone.utc),
        )
        self.db.add(payout)
        await self.db.commit()
        await self.db.refresh(payout)
        return payout

    async def process_payout(self, payout_id: uuid.UUID) -> Payout:
        result = await self.db.execute(
            select(Payout).where(Payout.id == payout_id)
        )
        payout = result.scalar_one_or_none()
        if payout is None:
            raise ValueError("Payout not found")
        if payout.status != PayoutStatus.pending:
            raise ValueError(
                f"Cannot process payout in status: {payout.status.value}"
            )

        payout.status = PayoutStatus.processing
        payout.processed_at = datetime.now(timezone.utc)
        await self.db.commit()

        try:
            if payout.payout_method == PayoutMethod.stripe:
                await self._process_stripe_payout(payout)
            elif payout.payout_method == PayoutMethod.paypal:
                await self._process_paypal_payout(payout)
            elif payout.payout_method == PayoutMethod.crypto:
                await self._process_crypto_payout(payout)
            elif payout.payout_method == PayoutMethod.bank:
                await self._process_bank_payout(payout)

            payout.status = PayoutStatus.completed
            payout.completed_at = datetime.now(timezone.utc)

            wallet_result = await self.db.execute(
                select(Wallet).where(Wallet.id == payout.wallet_id)
            )
            wallet = wallet_result.scalar_one_or_none()
            if wallet:
                wallet.pending_balance -= payout.amount

            await self.db.commit()
            await self.db.refresh(payout)
        except Exception as e:
            payout.status = PayoutStatus.failed
            payout.notes = str(e)
            await self.db.commit()
            await self.db.refresh(payout)
            raise ValueError(f"Payout processing failed: {e}")

        return payout

    async def _process_stripe_payout(self, payout: Payout) -> None:
        wallet_result = await self.db.execute(
            select(Wallet).where(Wallet.id == payout.wallet_id)
        )
        wallet = wallet_result.scalar_one_or_none()
        if not wallet or not wallet.stripe_account_id:
            raise ValueError(
                "No Stripe account linked to wallet"
            )

        try:
            transfer = stripe.Transfer.create(
                amount=int(payout.net_amount * 100),
                currency="usd",
                destination=wallet.stripe_account_id,
                metadata={"payout_id": str(payout.id)},
            )
            payout.stripe_transfer_id = transfer.id
        except stripe.error.StripeError as e:
            raise ValueError(f"Stripe transfer failed: {e}")

    async def _process_paypal_payout(self, payout: Payout) -> None:
        import paypalrestsdk

        wallet_result = await self.db.execute(
            select(Wallet).where(Wallet.id == payout.wallet_id)
        )
        wallet = wallet_result.scalar_one_or_none()
        if not wallet or not wallet.paypal_email:
            raise ValueError("No PayPal email linked to wallet")

        paypalrestsdk.configure({
            "mode": settings.PAYPAL_ENVIRONMENT,
            "client_id": settings.PAYPAL_CLIENT_ID,
            "client_secret": settings.PAYPAL_CLIENT_SECRET,
        })

        payout_batch = paypalrestsdk.Payout({
            "sender_batch_header": {
                "sender_batch_id": str(payout.id),
                "email_subject": "You have received a payout",
            },
            "items": [
                {
                    "recipient_type": "EMAIL",
                    "amount": {
                        "value": str(payout.net_amount),
                        "currency": "USD",
                    },
                    "receiver": wallet.paypal_email,
                    "note": "Payout from platform",
                }
            ],
        })

        if payout_batch.create():
            payout.paypal_payout_id = payout_batch.batch_header.payout_batch_id
        else:
            raise ValueError(
                f"PayPal payout failed: {payout_batch.error}"
            )

    async def _process_crypto_payout(self, payout: Payout) -> None:
        wallet_result = await self.db.execute(
            select(Wallet).where(Wallet.id == payout.wallet_id)
        )
        wallet = wallet_result.scalar_one_or_none()
        if not wallet or not wallet.crypto_wallet_address:
            raise ValueError(
                "No crypto wallet address linked"
            )

        payout.crypto_tx_hash = f"crypto_tx_{uuid.uuid4().hex[:16]}"

    async def _process_bank_payout(self, payout: Payout) -> None:
        details = payout.payout_method_details or {}
        required_fields = [
            "account_number", "routing_number", "bank_name"
        ]
        for field in required_fields:
            if field not in details:
                raise ValueError(
                    f"Missing bank detail: {field}"
                )

    async def cancel_payout(self, payout_id: uuid.UUID) -> Payout:
        result = await self.db.execute(
            select(Payout).where(Payout.id == payout_id)
        )
        payout = result.scalar_one_or_none()
        if payout is None:
            raise ValueError("Payout not found")
        if payout.status != PayoutStatus.pending:
            raise ValueError(
                "Only pending payouts can be cancelled"
            )

        wallet_result = await self.db.execute(
            select(Wallet).where(Wallet.id == payout.wallet_id)
        )
        wallet = wallet_result.scalar_one_or_none()
        if wallet:
            wallet.balance += payout.amount
            wallet.pending_balance -= payout.amount

        payout.status = PayoutStatus.cancelled
        await self.db.commit()
        await self.db.refresh(payout)
        return payout

    async def get_payout_history(
        self,
        user_id: str,
        limit: int = 20,
        offset: int = 0,
    ):
        result = await self.db.execute(
            select(Payout)
            .where(Payout.user_id == user_id)
            .order_by(Payout.requested_at.desc())
            .limit(limit)
            .offset(offset)
        )
        return result.scalars().all()

    async def get_payout(
        self, payout_id: uuid.UUID
    ) -> Optional[Payout]:
        result = await self.db.execute(
            select(Payout).where(Payout.id == payout_id)
        )
        return result.scalar_one_or_none()

    async def process_auto_withdrawals(self) -> list[Payout]:
        result = await self.db.execute(
            select(Wallet).where(
                Wallet.auto_withdraw_threshold.isnot(None),
                Wallet.balance >= Wallet.auto_withdraw_threshold,
            )
        )
        wallets = result.scalars().all()
        processed_payouts = []
        for wallet in wallets:
            try:
                amount = wallet.balance
                payout = await self.request_payout(
                    user_id=wallet.user_id,
                    amount=amount,
                    method=PayoutMethod.stripe
                    if wallet.stripe_account_id
                    else PayoutMethod.bank,
                    method_details={},
                )
                processed_payouts.append(payout)
            except (ValueError, Exception):
                continue
        return processed_payouts

    async def get_pending_payouts(self) -> list[Payout]:
        result = await self.db.execute(
            select(Payout).where(
                Payout.status == PayoutStatus.pending
            ).order_by(Payout.requested_at.asc())
        )
        return result.scalars().all()
