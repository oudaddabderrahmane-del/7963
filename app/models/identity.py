from sqlalchemy import (Column, Integer, String, Float, Boolean, DateTime,
                         Text, BigInteger, ForeignKey, func)
from sqlalchemy.dialects.postgresql import UUID, JSONB, ARRAY
from sqlalchemy.orm import relationship
import uuid

from app.core.database import Base


class IdentityGraph(Base):
    __tablename__ = "identity_graphs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    user_role = Column(String(20), nullable=False, index=True)

    interest_categories = Column(ARRAY(String), default=list)
    interest_vehicles = Column(ARRAY(String), default=list)
    interest_tracks = Column(ARRAY(String), default=list)
    preferred_content_types = Column(ARRAY(String), default=list)
    active_hours = Column(JSONB, default=dict)
    avg_session_duration_minutes = Column(Float, default=0.0)
    total_watch_time_minutes = Column(Float, default=0.0)
    content_diversity_score = Column(Float, default=0.0)
    engagement_frequency = Column(String(30), default="medium")

    embedding_vector = Column(ARRAY(Float), default=list)
    embedding_updated_at = Column(DateTime(timezone=True))

    skill_level = Column(String(30), default="beginner")
    performance_score = Column(Float, default=0.0)
    consistency_rating = Column(Float, default=0.0)

    recruitment_preferences = Column(JSONB, default=dict)
    hiring_patterns = Column(JSONB, default=dict)
    preferred_rider_profiles = Column(JSONB, default=dict)

    last_active_at = Column(DateTime(timezone=True))
    graph_version = Column(Integer, default=1)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    user = relationship("User")

    __table_args__ = (
        Index("idx_identity_graph_user_role", "user_role", "performance_score"),
        Index("idx_identity_graph_skill", "skill_level"),
    )


class UserBehaviorEvent(Base):
    __tablename__ = "user_behavior_events"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    event_type = Column(String(50), nullable=False, index=True)
    event_category = Column(String(30), nullable=False, index=True)
    target_id = Column(String(100))
    target_type = Column(String(30))
    event_value = Column(Float, default=1.0)
    session_id = Column(String(100))
    metadata_json = Column(JSONB, default=dict)
    ip_address = Column(String(45))
    user_agent = Column(String(500))
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    __table_args__ = (
        Index("idx_behavior_user_event_time", "user_id", "event_type", "created_at"),
        Index("idx_behavior_category_time", "event_category", "created_at"),
        Index("idx_behavior_target", "target_type", "target_id"),
    )
