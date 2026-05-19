from datetime import datetime, timezone
from sqlalchemy import Column, String, DateTime, Boolean, Text, Integer, Float

from common_pkg.database.base import Base
from sqlalchemy.dialects.postgresql import UUID, JSONB


class Stream(Base):
    __tablename__ = "streams"

    user_id = Column(UUID(as_uuid=False), nullable=False, index=True)
    title = Column(String(500), nullable=False)
    description = Column(Text, nullable=True)
    category = Column(String(100), nullable=True)
    tags = Column(JSONB, nullable=True)
    status = Column(String(20), default="live")
    stream_key = Column(String(255), unique=True, nullable=False)
    ingest_url = Column(Text, nullable=False)
    playback_url = Column(Text, nullable=True)
    thumbnail_url = Column(Text, nullable=True)
    viewer_count = Column(Integer, default=0)
    peak_viewers = Column(Integer, default=0)
    total_views = Column(Integer, default=0)
    total_likes = Column(Integer, default=0)
    total_chat_messages = Column(Integer, default=0)
    duration_seconds = Column(Integer, nullable=True)
    is_featured = Column(Boolean, default=False)
    boost_score = Column(Float, default=0.0)
    scheduled_start = Column(DateTime(timezone=True), nullable=True)
    started_at = Column(DateTime(timezone=True), nullable=True)
    ended_at = Column(DateTime(timezone=True), nullable=True)


class StreamChatMessage(Base):
    __tablename__ = "stream_chat_messages"

    stream_id = Column(UUID(as_uuid=False), nullable=False, index=True)
    user_id = Column(UUID(as_uuid=False), nullable=False)
    text = Column(Text, nullable=False)
    is_moderated = Column(Boolean, default=False)
    moderation_action = Column(String(20), nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))


class StreamTelemetry(Base):
    __tablename__ = "stream_telemetry"

    stream_id = Column(UUID(as_uuid=False), nullable=False, index=True)
    rider_id = Column(UUID(as_uuid=False), nullable=True)
    speed = Column(Float, nullable=True)
    rpm = Column(Float, nullable=True)
    throttle = Column(Float, nullable=True)
    brake = Column(Float, nullable=True)
    gear = Column(Integer, nullable=True)
    lateral_g = Column(Float, nullable=True)
    live_score = Column(Float, nullable=True)
    recorded_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
