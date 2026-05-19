from datetime import datetime, timezone
from sqlalchemy import Column, String, DateTime, Boolean, Text, Integer

from common_pkg.database.base import Base
from sqlalchemy.dialects.postgresql import UUID, JSONB


class Notification(Base):
    __tablename__ = "notifications"

    user_id = Column(UUID(as_uuid=False), nullable=False, index=True)
    event_type = Column(String(100), nullable=False)
    priority = Column(String(20), default="medium")
    title = Column(String(500), nullable=False)
    body = Column(Text, nullable=True)
    is_read = Column(Boolean, default=False)
    action_url = Column(Text, nullable=True)
    data = Column(JSONB, nullable=True)
    read_at = Column(DateTime(timezone=True), nullable=True)


class NotificationPreference(Base):
    __tablename__ = "notification_preferences"

    user_id = Column(UUID(as_uuid=False), unique=True, nullable=False, index=True)
    email_enabled = Column(Boolean, default=True)
    push_enabled = Column(Boolean, default=True)
    in_app_enabled = Column(Boolean, default=True)
    digest_frequency = Column(String(20), default="instant")
    quiet_hours_start = Column(String(5), nullable=True)
    quiet_hours_end = Column(String(5), nullable=True)
    muted_event_types = Column(JSONB, nullable=True)
    last_digest_sent = Column(DateTime(timezone=True), nullable=True)
