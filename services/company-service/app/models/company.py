from datetime import datetime, timezone
from sqlalchemy import String, Text, Integer, Boolean, ForeignKey, DateTime
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column
from common_pkg.database.base import Base


class SavedRider(Base):
    __tablename__ = "saved_riders"

    company_id: Mapped[str] = mapped_column(
        UUID(as_uuid=False), ForeignKey("company_profiles.id"), primary_key=True
    )
    rider_id: Mapped[str] = mapped_column(
        UUID(as_uuid=False), ForeignKey("rider_profiles.id"), primary_key=True
    )
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)


class CompanyProfile(Base):
    __tablename__ = "company_profiles"

    user_id: Mapped[str] = mapped_column(
        UUID(as_uuid=False), ForeignKey("users.id"), unique=True, nullable=False
    )
    company_name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    logo_url: Mapped[str | None] = mapped_column(Text, nullable=True)
    cover_url: Mapped[str | None] = mapped_column(Text, nullable=True)
    industry: Mapped[str] = mapped_column(String(100), nullable=False)
    company_size: Mapped[str] = mapped_column(String(50), nullable=False)
    location: Mapped[str | None] = mapped_column(String(255), nullable=True)
    website: Mapped[str | None] = mapped_column(String(500), nullable=True)
    social_links: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    is_verified: Mapped[bool] = mapped_column(Boolean, default=False)
    total_views: Mapped[int] = mapped_column(Integer, default=0)
