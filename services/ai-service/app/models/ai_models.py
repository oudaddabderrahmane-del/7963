from datetime import datetime, timezone
from sqlalchemy import Column, String, DateTime, JSON, Text, Float, ARRAY
from sqlalchemy.dialects.postgresql import UUID, JSONB

from common_pkg.database.base import Base


class IdentityGraph(Base):
    __tablename__ = "identity_graphs"

    user_id = Column(UUID(as_uuid=False), unique=True, nullable=False, index=True)
    interest_vector = Column(JSONB, nullable=True)
    skill_level = Column(String(20), default="beginner")
    preferred_content_types = Column(JSONB, nullable=True)
    preferred_categories = Column(JSONB, nullable=True)
    engagement_pattern = Column(JSONB, nullable=True)
    last_updated = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))


class UserBehaviorEvent(Base):
    __tablename__ = "user_behavior_events"

    user_id = Column(UUID(as_uuid=False), nullable=False, index=True)
    event_type = Column(String(100), nullable=False)
    event_data = Column(JSONB, nullable=True)
    session_id = Column(String(255), nullable=True)
    source = Column(String(100), nullable=True)
    created_at = Column(DateTime(timezone=True), index=True, default=lambda: datetime.now(timezone.utc))


class UserVector(Base):
    __tablename__ = "user_vectors"
    user_id = Column(String(36), unique=True, nullable=False, index=True)
    embedding = Column(JSONB, nullable=True)
    interests = Column(JSONB, nullable=True)
    engagement_score = Column(ARRAY(Float), nullable=True)
    last_updated = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))


class ContentVector(Base):
    __tablename__ = "content_vectors"
    content_id = Column(String(36), unique=True, nullable=False, index=True)
    content_type = Column(String(50), nullable=False)
    embedding = Column(JSONB, nullable=True)
    virality_score = Column(Float, default=0.0)
    engagement_rate = Column(Float, default=0.0)
    last_updated = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))


class InteractionEvent(Base):
    __tablename__ = "interaction_events"
    user_id = Column(String(36), nullable=False, index=True)
    content_id = Column(String(36), nullable=False, index=True)
    action = Column(String(50), nullable=False)
    metadata = Column(JSONB, nullable=True)
    session_id = Column(String(255), nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
