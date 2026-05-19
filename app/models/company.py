from sqlalchemy import (Column, Integer, String, Float, Boolean, DateTime,
                         Text, Index, ForeignKey, select, func)
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
import uuid

from app.core.database import Base


class CompanyProfile(Base):
    __tablename__ = "company_profiles"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    company_name = Column(String(200), nullable=False, index=True)
    industry = Column(String(100), default="motorsport")
    description = Column(Text)
    website = Column(String(500))
    logo_url = Column(String(500))
    size = Column(String(50))
    headquarters = Column(String(200))
    social_links = Column(JSONB, default=dict)
    is_verified = Column(Boolean, default=False)
    follower_count = Column(Integer, default=0)
    open_jobs_count = Column(Integer, default=0)
    active_sponsorships = Column(Integer, default=0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    user = relationship("User")
    jobs = relationship("RecruitmentJob", back_populates="company")
    sponsorships = relationship("SponsorshipDeal", back_populates="company")

    __table_args__ = (
        Index("idx_company_profile_name", "company_name"),
        Index("idx_company_profile_industry", "industry"),
    )
