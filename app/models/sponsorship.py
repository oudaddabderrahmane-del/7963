from sqlalchemy import (Column, Integer, String, Float, Boolean, DateTime,
                         Text, Index, ForeignKey, func)
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
import uuid
import enum

from app.core.database import Base


class DealStatus(str, enum.Enum):
    draft = "draft"
    pending = "pending"
    active = "active"
    completed = "completed"
    cancelled = "cancelled"
    terminated = "terminated"


class SponsorshipDeal(Base):
    __tablename__ = "sponsorship_deals"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    company_id = Column(UUID(as_uuid=True), ForeignKey("company_profiles.id", ondelete="CASCADE"), nullable=False)
    rider_id = Column(UUID(as_uuid=True), ForeignKey("rider_profiles.id", ondelete="CASCADE"), nullable=False)
    title = Column(String(200), nullable=False)
    description = Column(Text)
    status = Column(String(20), default="draft", index=True)
    value_amount = Column(Float, default=0.0)
    currency = Column(String(3), default="USD")
    start_date = Column(DateTime(timezone=True))
    end_date = Column(DateTime(timezone=True))
    terms = Column(JSONB, default=dict)
    benefits = Column(JSONB, default=list)
    obligations = Column(JSONB, default=list)
    roi_metrics = Column(JSONB, default=dict)
    is_signed_by_company = Column(Boolean, default=False)
    is_signed_by_rider = Column(Boolean, default=False)
    signed_at = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    company = relationship("CompanyProfile", back_populates="sponsorships")
    rider = relationship("RiderProfile")

    __table_args__ = (
        Index("idx_sponsorship_company", "company_id", "status"),
        Index("idx_sponsorship_rider", "rider_id", "status"),
        Index("idx_sponsorship_status", "status"),
    )


class SponsorshipContract(Base):
    __tablename__ = "sponsorship_contracts"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    deal_id = Column(UUID(as_uuid=True), ForeignKey("sponsorship_deals.id", ondelete="CASCADE"), nullable=False)
    contract_text = Column(Text)
    signed_by_company_at = Column(DateTime(timezone=True))
    signed_by_rider_at = Column(DateTime(timezone=True))
    ip_address_company = Column(String(45))
    ip_address_rider = Column(String(45))
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    deal = relationship("SponsorshipDeal")
