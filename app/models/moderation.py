from sqlalchemy import (Column, Integer, String, Float, Boolean, DateTime,
                         Text, ForeignKey, func)
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
import uuid

from app.core.database import Base


class ModerationReport(Base):
    __tablename__ = "moderation_reports"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    reporter_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"))
    target_id = Column(String(100), nullable=False, index=True)
    target_type = Column(String(30), nullable=False)
    target_user_id = Column(String(100))
    report_type = Column(String(30), nullable=False, index=True)
    reason = Column(Text)
    ai_toxicity_score = Column(Float, default=0.0)
    ai_spam_score = Column(Float, default=0.0)
    ai_bot_score = Column(Float, default=0.0)
    ai_overall_score = Column(Float, default=0.0)
    ai_action = Column(String(30), default="allow")
    reviewed_by = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"))
    reviewed_at = Column(DateTime(timezone=True))
    action_taken = Column(String(30))
    is_resolved = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    __table_args__ = (
        Index("idx_mod_target", "target_id", "target_type"),
        Index("idx_mod_type_status", "report_type", "is_resolved"),
        Index("idx_mod_ai_score", "ai_overall_score"),
    )


class ModeratedContent(Base):
    __tablename__ = "moderated_content"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    content_id = Column(String(100), nullable=False, index=True)
    content_type = Column(String(30), nullable=False)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"))
    moderation_status = Column(String(20), default="pending", index=True)
    ai_score = Column(Float, default=0.0)
    ai_reason = Column(String(200))
    action = Column(String(30), default="allow")
    flagged_at = Column(DateTime(timezone=True), server_default=func.now())
    resolved_at = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User")

    __table_args__ = (
        Index("idx_moderated_content", "content_id", "content_type"),
        Index("idx_moderated_status", "moderation_status", "action"),
    )
