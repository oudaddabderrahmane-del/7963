from datetime import datetime, timezone
from sqlalchemy import Column, String, DateTime, Boolean, Text, Integer, Float

from common_pkg.database.base import Base
from sqlalchemy.dialects.postgresql import UUID, JSONB


class PremiumSubscription(Base):
    __tablename__ = "premium_subscriptions"

    user_id = Column(UUID(as_uuid=False), unique=True, nullable=False, index=True)
    plan_type = Column(String(50), nullable=False)
    status = Column(String(20), default="active")
    amount = Column(Float, nullable=False)
    interval = Column(String(10), default="month")
    stripe_subscription_id = Column(String(255), nullable=True)
    current_period_start = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    current_period_end = Column(DateTime(timezone=True), nullable=True)
    cancelled_at = Column(DateTime(timezone=True), nullable=True)


class AdCampaign(Base):
    __tablename__ = "ad_campaigns"

    company_id = Column(UUID(as_uuid=False), nullable=False, index=True)
    title = Column(String(500), nullable=False)
    ad_type = Column(String(50), nullable=False)
    is_active = Column(Boolean, default=True)
    budget_total = Column(Float, nullable=False)
    budget_spent = Column(Float, default=0.0)
    cpm_bid = Column(Float, default=5.0)
    target_url = Column(Text, nullable=True)
    targeting = Column(JSONB, nullable=True)
    impressions = Column(Integer, default=0)
    clicks = Column(Integer, default=0)
    conversions = Column(Integer, default=0)
    started_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    ended_at = Column(DateTime(timezone=True), nullable=True)


class AdImpression(Base):
    __tablename__ = "ad_impressions"

    campaign_id = Column(UUID(as_uuid=False), nullable=False, index=True)
    user_id = Column(UUID(as_uuid=False), nullable=True)
    content_id = Column(UUID(as_uuid=False), nullable=True)
    ad_type = Column(String(50), nullable=False)
    was_clicked = Column(Boolean, default=False)
    cost = Column(Float, nullable=False)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))


class ContentBoost(Base):
    __tablename__ = "content_boosts"

    user_id = Column(UUID(as_uuid=False), nullable=False, index=True)
    content_id = Column(UUID(as_uuid=False), nullable=False)
    content_type = Column(String(50), nullable=False)
    boost_type = Column(String(50), default="promote")
    amount = Column(Float, nullable=False)
    multiplier = Column(Float, default=1.0)
    status = Column(String(20), default="active")
    expires_at = Column(DateTime(timezone=True), nullable=False)


class Transaction(Base):
    __tablename__ = "transactions"

    user_id = Column(UUID(as_uuid=False), nullable=False, index=True)
    transaction_type = Column(String(50), nullable=False)
    amount = Column(Float, nullable=False)
    currency = Column(String(3), default="usd")
    status = Column(String(20), default="pending")
    stripe_payment_intent_id = Column(String(255), nullable=True)
    description = Column(Text, nullable=True)
    metadata = Column(JSONB, nullable=True)
