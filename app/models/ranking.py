from sqlalchemy import (Column, Integer, String, Float, Boolean, DateTime,
                         Index, ForeignKey, func, UniqueConstraint)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
import uuid

from app.core.database import Base


class RiderRanking(Base):
    __tablename__ = "rider_rankings"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    rider_id = Column(UUID(as_uuid=True), ForeignKey("rider_profiles.id", ondelete="CASCADE"), nullable=False)
    category = Column(String(100), nullable=False, index=True)
    country = Column(String(100), index=True)
    global_rank = Column(Integer, index=True)
    country_rank = Column(Integer)
    category_rank = Column(Integer, index=True)
    total_points = Column(Float, default=0.0)
    previous_rank = Column(Integer)
    rank_change = Column(Integer, default=0)
    total_races = Column(Integer, default=0)
    wins = Column(Integer, default=0)
    podiums = Column(Integer, default=0)
    avg_score = Column(Float, default=0.0)
    trend = Column(String(10), default="stable")
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    rider = relationship("RiderProfile")

    __table_args__ = (
        Index("idx_ranking_global", "global_rank"),
        Index("idx_ranking_category", "category", "category_rank"),
        Index("idx_ranking_country", "country", "country_rank"),
        UniqueConstraint("rider_id", "category", name="uq_rider_category_rank"),
    )


class LeaderboardEntry(Base):
    __tablename__ = "leaderboard_entries"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    rider_id = Column(UUID(as_uuid=True), ForeignKey("rider_profiles.id", ondelete="CASCADE"), nullable=False)
    leaderboard_type = Column(String(50), nullable=False, index=True)
    score = Column(Float, default=0.0, index=True)
    metadata_json = Column(String(500))
    period_start = Column(DateTime(timezone=True))
    period_end = Column(DateTime(timezone=True))
    rank = Column(Integer)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    rider = relationship("RiderProfile")

    __table_args__ = (
        Index("idx_leaderboard_type_score", "leaderboard_type", "score"),
        Index("idx_leaderboard_period", "leaderboard_type", "period_start"),
    )
