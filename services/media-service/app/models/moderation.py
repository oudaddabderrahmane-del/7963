from datetime import datetime
from sqlalchemy import String, Float, Text, ForeignKey, Boolean
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column
from common_pkg.database.base import Base


class ModerationResult(Base):
    __tablename__ = "moderation_results"

    media_id: Mapped[str] = mapped_column(UUID(as_uuid=False), ForeignKey("media_files.id"), nullable=False, index=True)
    model_version: Mapped[str] = mapped_column(String(50), nullable=False)
    nsfw_score: Mapped[float] = mapped_column(Float, default=0.0)
    violence_score: Mapped[float] = mapped_column(Float, default=0.0)
    spam_score: Mapped[float] = mapped_column(Float, default=0.0)
    toxicity_score: Mapped[float] = mapped_column(Float, default=0.0)
    overall_score: Mapped[float] = mapped_column(Float, default=0.0)
    is_flagged: Mapped[bool] = mapped_column(Boolean, default=False)
    flags: Mapped[list | None] = mapped_column(JSONB, nullable=True)
    details: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    action: Mapped[str | None] = mapped_column(String(20), nullable=True)
    reviewed_by: Mapped[str | None] = mapped_column(UUID(as_uuid=False), nullable=True)

    created_at: Mapped[datetime] = mapped_column(default=datetime.utcnow)


class ModerationQueueItem(Base):
    __tablename__ = "moderation_queue"

    media_id: Mapped[str] = mapped_column(UUID(as_uuid=False), ForeignKey("media_files.id"), nullable=False)
    media_type: Mapped[str] = mapped_column(String(20), nullable=False)
    reason: Mapped[str] = mapped_column(String(200), nullable=False)
    score: Mapped[float] = mapped_column(Float, nullable=False)
    status: Mapped[str] = mapped_column(String(20), default="pending")
    assigned_to: Mapped[str | None] = mapped_column(UUID(as_uuid=False), nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    created_at: Mapped[datetime] = mapped_column(default=datetime.utcnow)
    reviewed_at: Mapped[datetime | None] = mapped_column(nullable=True)
