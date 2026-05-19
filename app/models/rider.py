from sqlalchemy import (Column, Integer, BigInteger, String, Float,
                         Boolean, DateTime, Text, JSON, Index,
                         UniqueConstraint, ForeignKey, select, func)
from sqlalchemy.dialects.postgresql import UUID, ARRAY, JSONB
from sqlalchemy.orm import relationship
import uuid

from app.core.database import Base


class RiderProfile(Base):
    __tablename__ = "rider_profiles"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    category = Column(String(100), nullable=False, index=True)
    bio = Column(Text)
    team = Column(String(200))
    nationality = Column(String(100), index=True)
    birth_date = Column(String(20))
    rider_score = Column(Float, default=0.0, index=True)
    consistency_score = Column(Float, default=0.0)
    speed_score = Column(Float, default=0.0)
    smoothness_score = Column(Float, default=0.0)
    precision_score = Column(Float, default=0.0)
    total_races = Column(Integer, default=0)
    wins = Column(Integer, default=0)
    podiums = Column(Integer, default=0)
    is_available = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    user = relationship("User")
    stats = relationship("RiderStat", back_populates="rider", uselist=False)

    __table_args__ = (
        Index("idx_rider_profile_score", "rider_score", "category"),
        Index("idx_rider_profile_nationality", "nationality", "rider_score"),
    )


class RiderCV(Base):
    __tablename__ = "rider_cvs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    full_name = Column(String(200), nullable=False)
    nationality = Column(String(100))
    date_of_birth = Column(String(20))
    category = Column(String(100), nullable=False)
    team = Column(String(200))
    bio = Column(Text)
    achievements = Column(JSONB, default=list)
    experience = Column(JSONB, default=list)
    equipment = Column(JSONB, default=list)
    social_links = Column(JSONB, default=dict)
    stats = Column(JSONB, default=dict)
    is_public = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    user = relationship("User")

    __table_args__ = (
        Index("idx_rider_cv_category", "category"),
    )


class RiderStat(Base):
    __tablename__ = "rider_stats"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    rider_id = Column(UUID(as_uuid=True), ForeignKey("rider_profiles.id", ondelete="CASCADE"), unique=True, nullable=False)
    total_sessions = Column(Integer, default=0)
    total_laps = Column(Integer, default=0)
    total_distance_km = Column(Float, default=0.0)
    total_time_hours = Column(Float, default=0.0)
    avg_speed_kmh = Column(Float, default=0.0)
    max_speed_kmh = Column(Float, default=0.0)
    best_lap_time = Column(Float)
    avg_lap_time = Column(Float)
    total_followers_gained = Column(Integer, default=0)
    total_views = Column(BigInteger, default=0)
    engagement_rate = Column(Float, default=0.0)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    rider = relationship("RiderProfile", back_populates="stats")
