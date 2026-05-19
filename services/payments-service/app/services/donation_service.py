from decimal import Decimal
from typing import Optional, Any
import uuid
from datetime import datetime, timezone

from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession
import stripe

from app.models.payments import (
    Donation,
    SuperChat,
    Wallet,
    Transaction,
    TransactionType,
    TransactionStatus,
)
from app.config import settings


class DonationService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def send_donation(
        self,
        sender_id: str,
        receiver_id: str,
        stream_id: Optional[str] = None,
        amount: Decimal = Decimal("0.00"),
        message: Optional[str] = None,
        is_anonymous: bool = False,
    ) -> Donation:
        amount = amount.quantize(Decimal("0.01"))
        if amount <= Decimal("0"):
            raise ValueError("Donation amount must be positive")

        sender_wallet = await self._get_wallet(sender_id)
        if sender_wallet is None:
            sender_wallet = await self._create_wallet(sender_id)

        if sender_wallet.balance < amount:
            raise ValueError("Insufficient balance")

        fee = (amount * Decimal(str(settings.PLATFORM_FEE_PERCENTAGE))).quantize(
            Decimal("0.01")
        )
        net_amount = (amount - fee).quantize(Decimal("0.01"))

        stripe_payment_intent_id = None
        if sender_wallet.stripe_account_id:
            try:
                intent = stripe.PaymentIntent.create(
                    amount=int(amount * 100),
                    currency="usd",
                    metadata={
                        "type": "donation",
                        "sender_id": sender_id,
                        "receiver_id": receiver_id,
                    },
                )
                stripe_payment_intent_id = intent.id
            except stripe.error.StripeError:
                pass

        donation = Donation(
            id=uuid.uuid4(),
            sender_id=sender_id,
            receiver_id=receiver_id,
            stream_id=stream_id,
            amount=amount,
            currency="USD",
            message=message,
            is_anonymous=is_anonymous,
            stripe_payment_intent_id=stripe_payment_intent_id,
        )
        self.db.add(donation)

        sender_wallet.balance -= amount

        sender_txn = Transaction(
            id=uuid.uuid4(),
            wallet_id=sender_wallet.id,
            type=TransactionType.donation,
            amount=amount,
            fee=fee,
            net_amount=net_amount,
            currency="USD",
            status=TransactionStatus.completed,
            description=f"Donation to {receiver_id}",
            reference_type="donation",
            reference_id=str(donation.id),
            metadata={
                "receiver_id": receiver_id,
                "stream_id": stream_id,
                "is_anonymous": is_anonymous,
            },
        )
        self.db.add(sender_txn)

        receiver_wallet = await self._get_wallet(receiver_id)
        if receiver_wallet is None:
            receiver_wallet = await self._create_wallet(receiver_id)

        receiver_wallet.balance += net_amount
        receiver_wallet.lifetime_earnings += net_amount

        receiver_txn = Transaction(
            id=uuid.uuid4(),
            wallet_id=receiver_wallet.id,
            type=TransactionType.payment,
            amount=net_amount,
            fee=Decimal("0"),
            net_amount=net_amount,
            currency="USD",
            status=TransactionStatus.completed,
            description=f"Donation from {sender_id}",
            reference_type="donation",
            reference_id=str(donation.id),
            metadata={
                "sender_id": sender_id,
                "stream_id": stream_id,
            },
        )
        self.db.add(receiver_txn)

        await self.db.commit()
        await self.db.refresh(donation)
        return donation

    async def get_donations_received(
        self,
        user_id: str,
        limit: int = 20,
        offset: int = 0,
    ):
        result = await self.db.execute(
            select(Donation)
            .where(Donation.receiver_id == user_id)
            .order_by(Donation.created_at.desc())
            .limit(limit)
            .offset(offset)
        )
        return result.scalars().all()

    async def get_donations_sent(
        self,
        user_id: str,
        limit: int = 20,
        offset: int = 0,
    ):
        result = await self.db.execute(
            select(Donation)
            .where(Donation.sender_id == user_id)
            .order_by(Donation.created_at.desc())
            .limit(limit)
            .offset(offset)
        )
        return result.scalars().all()

    async def send_super_chat(
        self,
        user_id: str,
        stream_id: str,
        amount: Decimal,
        message: Optional[str] = None,
        color: Optional[str] = "#FFD700",
        duration_minutes: Optional[int] = 5,
    ) -> SuperChat:
        amount = amount.quantize(Decimal("0.01"))
        if amount <= Decimal("0"):
            raise ValueError("Super Chat amount must be positive")

        wallet = await self._get_wallet(user_id)
        if wallet is None:
            wallet = await self._create_wallet(user_id)

        if wallet.balance < amount:
            raise ValueError("Insufficient balance")

        fee = (amount * Decimal(str(settings.PLATFORM_FEE_PERCENTAGE))).quantize(
            Decimal("0.01")
        )
        net_amount = (amount - fee).quantize(Decimal("0.01"))

        super_chat = SuperChat(
            id=uuid.uuid4(),
            user_id=user_id,
            stream_id=stream_id,
            amount=amount,
            currency="USD",
            message=message,
            highlighted=True,
            color=color,
            duration_minutes=duration_minutes,
        )
        self.db.add(super_chat)

        wallet.balance -= amount

        txn = Transaction(
            id=uuid.uuid4(),
            wallet_id=wallet.id,
            type=TransactionType.super_chat,
            amount=amount,
            fee=fee,
            net_amount=net_amount,
            currency="USD",
            status=TransactionStatus.completed,
            description=f"Super Chat in stream {stream_id}",
            reference_type="super_chat",
            reference_id=str(super_chat.id),
            metadata={
                "stream_id": stream_id,
                "color": color,
                "duration_minutes": duration_minutes,
            },
        )
        self.db.add(txn)

        await self.db.commit()
        await self.db.refresh(super_chat)
        return super_chat

    async def get_super_chats(
        self, stream_id: str
    ) -> list[SuperChat]:
        result = await self.db.execute(
            select(SuperChat)
            .where(SuperChat.stream_id == stream_id)
            .order_by(SuperChat.created_at.desc())
        )
        return result.scalars().all()

    async def highlight_super_chat(
        self,
        super_chat_id: uuid.UUID,
        color: str = "#FFD700",
        duration: int = 5,
    ) -> SuperChat:
        result = await self.db.execute(
            select(SuperChat).where(SuperChat.id == super_chat_id)
        )
        super_chat = result.scalar_one_or_none()
        if super_chat is None:
            raise ValueError("Super Chat not found")

        super_chat.highlighted = True
        super_chat.color = color
        super_chat.duration_minutes = duration
        await self.db.commit()
        await self.db.refresh(super_chat)
        return super_chat

    async def _get_wallet(self, user_id: str) -> Optional[Wallet]:
        result = await self.db.execute(
            select(Wallet).where(Wallet.user_id == user_id)
        )
        return result.scalar_one_or_none()

    async def _create_wallet(self, user_id: str) -> Wallet:
        wallet = Wallet(
            id=uuid.uuid4(),
            user_id=user_id,
            balance=Decimal("0.00"),
            pending_balance=Decimal("0.00"),
            lifetime_earnings=Decimal("0.00"),
            currency="USD",
        )
        self.db.add(wallet)
        await self.db.commit()
        await self.db.refresh(wallet)
        return wallet
