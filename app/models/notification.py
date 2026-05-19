from sqlalchemy import (Column, Integer, String, Float, Boolean, DateTime,
                         Text, ForeignKey, func, Enum as SAEnum)
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
import uuid
import enum

from app.core.database import Base


class NotificationPriority(str, enum.Enum):
    low = "low"
    medium = "medium"
    high = "high"
    critical = "critical"


class NotificationChannel(str, enum.Enum):
    in_app = "in_app"
    push = "push"
    email = "email"
    websocket = "websocket"


class Notification(Base):
    __tablename__ = "notifications"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    event_type = Column(String(50), nullable=False, index=True)
    priority = Column(String(20), default="medium", index=True)
    channel = Column(String(20), default="in_app")
    title = Column(String(200))
    body = Column(Text)
    data = Column(JSONB, default=dict)
    action_url = Column(String(500))
    is_read = Column(Boolean, default=False)
    is_delivered = Column(Boolean, default=False)
    delivered_at = Column(DateTime(timezone=True))
    read_at = Column(DateTime(timezone=True))
    expires_at = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User")

    __table_args__ = (
        Index("idx_notif_user_read", "user_id", "is_read", "created_at"),
        Index("idx_notif_user_priority", "user_id", "priority", "created_at"),
        Index("idx_notif_event_type", "event_type", "created_at"),
        Index("idx_notif_delivery", "is_delivered", "created_at"),
    )


class NotificationPreference(Base):
    __tablename__ = "notification_preferences"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    push_enabled = Column(Boolean, default=True)
    email_enabled = Column(Boolean, default=True)
    follower_alerts = Column(Boolean, default=True)
    sponsorship_alerts = Column(Boolean, default=True)
    live_alerts = Column(Boolean, default=True)
    ranking_alerts = Column(Boolean, default=True)
    recommendation_alerts = Column(Boolean, default=False)
    job_application_alerts = Column(Boolean, default=True)
    quiet_hours_start = Column(String(5))
    quiet_hours_end = Column(String(5))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    user = relationship("User")
