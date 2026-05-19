from sqlalchemy import (Column, Integer, String, Float, Boolean, DateTime,
                         Text, BigInteger, ForeignKey, func)
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
import uuid

from app.core.database import Base


class AdCampaign(Base):
    __tablename__ = "ad_campaigns"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    company_id = Column(UUID(as_uuid=True), ForeignKey("company_profiles.id", ondelete="CASCADE"), nullable=False)
    title = Column(String(200), nullable=False)
    ad_type = Column(String(30), nullable=False, index=True)
    target_url = Column(String(500))
    media_id = Column(String(100))
    budget_total = Column(Float, default=0.0)
    budget_daily = Column(Float, default=0.0)
    currency = Column(String(3), default="USD")
    bid_type = Column(String(20), default="cpm")
    bid_amount = Column(Float, default=0.0)
    target_categories = Column(JSONB, default=list)
    target_audience = Column(JSONB, default=dict)
    impressions_total = Column(BigInteger, default=0)
    clicks_total = Column(BigInteger, default=0)
    spend_total = Column(Float, default=0.0)
    is_active = Column(Boolean, default=True)
    starts_at = Column(DateTime(timezone=True))
    ends_at = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    company = relationship("CompanyProfile")

    __table_args__ = (
        Index("idx_ad_campaign_active", "is_active", "ad_type"),
        Index("idx_ad_campaign_company", "company_id", "is_active"),
    )


class AdImpression(Base):
    __tablename__ = "ad_impressions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    campaign_id = Column(UUID(as_uuid=True), ForeignKey("ad_campaigns.id", ondelete="CASCADE"), nullable=False)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"))
    ad_type = Column(String(30), nullable=False)
    placement = Column(String(50))
    was_clicked = Column(Boolean, default=False)
    revenue_earned = Column(Float, default=0.0)
    ip_address = Column(String(45))
    user_agent = Column(String(500))
    session_id = Column(String(100))
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    __table_args__ = (
        Index("idx_ad_impression_campaign", "campaign_id", "created_at"),
        Index("idx_ad_impression_user", "user_id"),
    )


class PremiumSubscription(Base):
    __tablename__ = "premium_subscriptions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    plan_type = Column(String(30), nullable=False, index=True)
    status = Column(String(20), default="active", index=True)
    stripe_customer_id = Column(String(100))
    stripe_subscription_id = Column(String(100))
    amount = Column(Float, default=0.0)
    currency = Column(String(3), default="USD")
    interval = Column(String(20), default="monthly")
    current_period_start = Column(DateTime(timezone=True))
    current_period_end = Column(DateTime(timezone=True))
    trial_end = Column(DateTime(timezone=True))
    cancelled_at = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    user = relationship("User")

    __table_args__ = (
        Index("idx_subscription_user", "user_id", "status"),
        Index("idx_subscription_plan", "plan_type", "status"),
    )


class Transaction(Base):
    __tablename__ = "transactions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    transaction_type = Column(String(30), nullable=False, index=True)
    amount = Column(Float, nullable=False)
    currency = Column(String(3), default="USD")
    status = Column(String(20), default="pending", index=True)
    payment_method = Column(String(50))
    stripe_payment_intent_id = Column(String(100))
    description = Column(String(500))
    metadata = Column(JSONB, default=dict)
    receipt_url = Column(String(500))
    refunded_at = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User")

    __table_args__ = (
        Index("idx_transaction_user", "user_id", "created_at"),
        Index("idx_transaction_type", "transaction_type", "status"),
        Index("idx_transaction_stripe", "stripe_payment_intent_id"),
    )


class ContentBoost(Base):
    __tablename__ = "content_boosts"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    content_id = Column(String(100), nullable=False, index=True)
    content_type = Column(String(30), nullable=False)
    boost_type = Column(String(20), default="promote")
    amount_spent = Column(Float, default=0.0)
    currency = Column(String(3), default="USD")
    target_impressions = Column(Integer, default=0)
    actual_impressions = Column(Integer, default=0)
    target_clicks = Column(Integer, default=0)
    actual_clicks = Column(Integer, default=0)
    is_active = Column(Boolean, default=True)
    starts_at = Column(DateTime(timezone=True))
    ends_at = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User")

    __table_args__ = (
        Index("idx_boost_content", "content_id", "content_type", "is_active"),
        Index("idx_boost_user", "user_id"),
    )
