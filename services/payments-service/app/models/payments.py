import uuid
from datetime import datetime
from decimal import Decimal
from sqlalchemy import (
    Column, String, Numeric, DateTime, ForeignKey, Text, Enum as SAEnum,
    UniqueConstraint, Index, JSON, Boolean, Integer, Float,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from sqlalchemy.sql import func
import enum


class Base(DeclarativeBase):
    pass


class TransactionType(str, enum.Enum):
    deposit = "deposit"
    withdraw = "withdraw"
    payment = "payment"
    refund = "refund"
    revenue_share = "revenue_share"
    donation = "donation"
    super_chat = "super_chat"
    sponsorship = "sponsorship"
    affiliate = "affiliate"
    ad_revenue = "ad_revenue"
    subscription = "subscription"


class TransactionStatus(str, enum.Enum):
    pending = "pending"
    completed = "completed"
    failed = "failed"
    cancelled = "cancelled"
    refunded = "refunded"


class PayoutStatus(str, enum.Enum):
    pending = "pending"
    processing = "processing"
    completed = "completed"
    failed = "failed"
    cancelled = "cancelled"


class PayoutMethod(str, enum.Enum):
    stripe = "stripe"
    paypal = "paypal"
    crypto = "crypto"
    bank = "bank"


class PaymentMethod(str, enum.Enum):
    stripe = "stripe"
    paypal = "paypal"
    crypto = "crypto"
    bank = "bank"


class SubscriptionTier(str, enum.Enum):
    fan = "fan"
    team = "team"
    sponsor = "sponsor"


class SubscriptionStatus(str, enum.Enum):
    active = "active"
    cancelled = "cancelled"
    past_due = "past_due"
    unpaid = "unpaid"
    trialing = "trialing"


class Wallet(Base):
    __tablename__ = "wallets"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    user_id: Mapped[str] = mapped_column(
        String(255), unique=True, nullable=False, index=True
    )
    balance: Mapped[Decimal] = mapped_column(
        Numeric(12, 2), nullable=False, default=Decimal("0.00")
    )
    pending_balance: Mapped[Decimal] = mapped_column(
        Numeric(12, 2), nullable=False, default=Decimal("0.00")
    )
    lifetime_earnings: Mapped[Decimal] = mapped_column(
        Numeric(12, 2), nullable=False, default=Decimal("0.00")
    )
    currency: Mapped[str] = mapped_column(
        String(10), nullable=False, default="USD"
    )
    stripe_account_id: Mapped[str | None] = mapped_column(
        String(255), nullable=True
    )
    paypal_email: Mapped[str | None] = mapped_column(String(255), nullable=True)
    crypto_wallet_address: Mapped[str | None] = mapped_column(
        String(255), nullable=True
    )
    auto_withdraw_threshold: Mapped[Decimal | None] = mapped_column(
        Numeric(12, 2), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    transactions = relationship(
        "Transaction", back_populates="wallet", lazy="selectin"
    )
    payouts = relationship("Payout", back_populates="wallet", lazy="selectin")


class Transaction(Base):
    __tablename__ = "transactions"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    wallet_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("wallets.id"), nullable=False, index=True
    )
    type: Mapped[TransactionType] = mapped_column(
        SAEnum(TransactionType), nullable=False, index=True
    )
    amount: Mapped[Decimal] = mapped_column(
        Numeric(12, 2), nullable=False
    )
    fee: Mapped[Decimal] = mapped_column(
        Numeric(12, 2), nullable=False, default=Decimal("0.00")
    )
    net_amount: Mapped[Decimal] = mapped_column(
        Numeric(12, 2), nullable=False
    )
    currency: Mapped[str] = mapped_column(
        String(10), nullable=False, default="USD"
    )
    status: Mapped[TransactionStatus] = mapped_column(
        SAEnum(TransactionStatus), nullable=False, default=TransactionStatus.pending
    )
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    reference_type: Mapped[str | None] = mapped_column(
        String(100), nullable=True
    )
    reference_id: Mapped[str | None] = mapped_column(String(255), nullable=True)
    payment_method: Mapped[PaymentMethod | None] = mapped_column(
        SAEnum(PaymentMethod), nullable=True
    )
    stripe_payment_intent_id: Mapped[str | None] = mapped_column(
        String(255), nullable=True
    )
    paypal_payment_id: Mapped[str | None] = mapped_column(
        String(255), nullable=True
    )
    metadata: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), index=True
    )

    wallet = relationship("Wallet", back_populates="transactions")

    __table_args__ = (
        Index("ix_transactions_wallet_type", "wallet_id", "type"),
    )


class Payout(Base):
    __tablename__ = "payouts"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    wallet_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("wallets.id"), nullable=False, index=True
    )
    user_id: Mapped[str] = mapped_column(
        String(255), nullable=False, index=True
    )
    amount: Mapped[Decimal] = mapped_column(
        Numeric(12, 2), nullable=False
    )
    fee: Mapped[Decimal] = mapped_column(
        Numeric(12, 2), nullable=False, default=Decimal("0.00")
    )
    net_amount: Mapped[Decimal] = mapped_column(
        Numeric(12, 2), nullable=False
    )
    currency: Mapped[str] = mapped_column(
        String(10), nullable=False, default="USD"
    )
    status: Mapped[PayoutStatus] = mapped_column(
        SAEnum(PayoutStatus), nullable=False, default=PayoutStatus.pending
    )
    payout_method: Mapped[PayoutMethod] = mapped_column(
        SAEnum(PayoutMethod), nullable=False
    )
    payout_method_details: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    stripe_transfer_id: Mapped[str | None] = mapped_column(
        String(255), nullable=True
    )
    paypal_payout_id: Mapped[str | None] = mapped_column(
        String(255), nullable=True
    )
    crypto_tx_hash: Mapped[str | None] = mapped_column(
        String(255), nullable=True
    )
    requested_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    processed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    completed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    wallet = relationship("Wallet", back_populates="payouts")


class Subscription(Base):
    __tablename__ = "subscriptions"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    user_id: Mapped[str] = mapped_column(
        String(255), nullable=False, index=True
    )
    creator_id: Mapped[str] = mapped_column(
        String(255), nullable=False, index=True
    )
    tier: Mapped[SubscriptionTier] = mapped_column(
        SAEnum(SubscriptionTier), nullable=False
    )
    price: Mapped[Decimal] = mapped_column(
        Numeric(10, 2), nullable=False
    )
    currency: Mapped[str] = mapped_column(
        String(10), nullable=False, default="USD"
    )
    status: Mapped[SubscriptionStatus] = mapped_column(
        SAEnum(SubscriptionStatus),
        nullable=False,
        default=SubscriptionStatus.active,
    )
    stripe_subscription_id: Mapped[str | None] = mapped_column(
        String(255), nullable=True
    )
    paypal_agreement_id: Mapped[str | None] = mapped_column(
        String(255), nullable=True
    )
    current_period_start: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    current_period_end: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    trial_end: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    cancelled_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    __table_args__ = (
        Index("ix_subscriptions_user_creator", "user_id", "creator_id"),
    )


class RevenueShare(Base):
    __tablename__ = "revenue_shares"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    transaction_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("transactions.id"), nullable=False
    )
    creator_id: Mapped[str] = mapped_column(
        String(255), nullable=False, index=True
    )
    platform_fee: Mapped[Decimal] = mapped_column(
        Numeric(12, 2), nullable=False
    )
    creator_earnings: Mapped[Decimal] = mapped_column(
        Numeric(12, 2), nullable=False
    )
    affiliate_earnings: Mapped[Decimal] = mapped_column(
        Numeric(12, 2), nullable=False, default=Decimal("0.00")
    )
    platform_percentage: Mapped[float] = mapped_column(
        Float, nullable=False
    )
    creator_percentage: Mapped[float] = mapped_column(
        Float, nullable=False
    )
    calculated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )


class Donation(Base):
    __tablename__ = "donations"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    sender_id: Mapped[str] = mapped_column(
        String(255), nullable=False, index=True
    )
    receiver_id: Mapped[str] = mapped_column(
        String(255), nullable=False, index=True
    )
    stream_id: Mapped[str | None] = mapped_column(String(255), nullable=True)
    amount: Mapped[Decimal] = mapped_column(
        Numeric(12, 2), nullable=False
    )
    currency: Mapped[str] = mapped_column(
        String(10), nullable=False, default="USD"
    )
    message: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_anonymous: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False
    )
    stripe_payment_intent_id: Mapped[str | None] = mapped_column(
        String(255), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )


class SuperChat(Base):
    __tablename__ = "super_chats"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    user_id: Mapped[str] = mapped_column(
        String(255), nullable=False, index=True
    )
    stream_id: Mapped[str] = mapped_column(
        String(255), nullable=False, index=True
    )
    amount: Mapped[Decimal] = mapped_column(
        Numeric(12, 2), nullable=False
    )
    currency: Mapped[str] = mapped_column(
        String(10), nullable=False, default="USD"
    )
    message: Mapped[str | None] = mapped_column(Text, nullable=True)
    highlighted: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False
    )
    color: Mapped[str | None] = mapped_column(String(50), nullable=True)
    duration_minutes: Mapped[int | None] = mapped_column(Integer, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
