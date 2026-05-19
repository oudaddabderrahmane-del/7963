from datetime import datetime
from sqlalchemy import String, Float, Boolean, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column
from common_pkg.database.base import Base


class ContentScore(Base):
    __tablename__ = "content_scores"

    content_id: Mapped[str] = mapped_column(
        UUID(as_uuid=False), unique=True, nullable=False, index=True
    )
    content_type: Mapped[str] = mapped_column(String(50), nullable=False)
    engagement_score: Mapped[float] = mapped_column(Float, default=0.0)
    watch_time_score: Mapped[float] = mapped_column(Float, default=0.0)
    relevance_score: Mapped[float] = mapped_column(Float, default=0.0)
    rider_boost_score: Mapped[float] = mapped_column(Float, default=0.0)
    trending_score: Mapped[float] = mapped_column(Float, default=0.0)
    total_score: Mapped[float] = mapped_column(Float, default=0.0)
    viral_score: Mapped[float] = mapped_column(Float, default=0.0)
    is_viral: Mapped[bool] = mapped_column(Boolean, default=False)
    last_calculated: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    def __repr__(self) -> str:
        return f"<ContentScore {self.content_id} ({self.content_type})>"


class EngagementSignal(Base):
    __tablename__ = "engagement_signals"

    user_id: Mapped[str] = mapped_column(UUID(as_uuid=False), nullable=False, index=True)
    content_id: Mapped[str] = mapped_column(UUID(as_uuid=False), nullable=False, index=True)
    content_type: Mapped[str] = mapped_column(String(50), nullable=False)
    engagement_type: Mapped[str] = mapped_column(String(50), nullable=False)
    weight: Mapped[float] = mapped_column(Float, default=1.0)
    metadata_json: Mapped[dict | None] = mapped_column(JSONB, nullable=True)

    def __repr__(self) -> str:
        return f"<EngagementSignal {self.content_id} {self.engagement_type}>"
