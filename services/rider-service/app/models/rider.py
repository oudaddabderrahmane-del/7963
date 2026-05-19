from datetime import date, datetime
from sqlalchemy import String, Text, Integer, Float, Boolean, Date, ForeignKey
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column
from common_pkg.database.base import Base


class RiderProfile(Base):
    __tablename__ = "rider_profiles"

    user_id: Mapped[str] = mapped_column(
        UUID(as_uuid=False), ForeignKey("users.id"), unique=True, nullable=False
    )
    display_name: Mapped[str] = mapped_column(String(255), nullable=False)
    bio: Mapped[str | None] = mapped_column(Text, nullable=True)
    avatar_url: Mapped[str | None] = mapped_column(Text, nullable=True)
    cover_url: Mapped[str | None] = mapped_column(Text, nullable=True)
    discipline: Mapped[str] = mapped_column(String(100), nullable=False)
    sport: Mapped[str] = mapped_column(String(100), nullable=False)
    vehicle_type: Mapped[str] = mapped_column(String(50), nullable=False)
    location: Mapped[str | None] = mapped_column(String(255), nullable=True)
    team_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    sponsors: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    social_links: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    total_followers: Mapped[int] = mapped_column(Integer, default=0)
    total_views: Mapped[int] = mapped_column(Integer, default=0)
    ranking_score: Mapped[float] = mapped_column(Float, default=0.0)
    ranking_category: Mapped[str | None] = mapped_column(String(100), nullable=True)


class RiderStat(Base):
    __tablename__ = "rider_stats"

    rider_id: Mapped[str] = mapped_column(
        UUID(as_uuid=False), ForeignKey("rider_profiles.id"), nullable=False
    )
    content_count: Mapped[int] = mapped_column(Integer, default=0)
    video_count: Mapped[int] = mapped_column(Integer, default=0)
    live_count: Mapped[int] = mapped_column(Integer, default=0)
    total_views: Mapped[int] = mapped_column(Integer, default=0)
    total_likes: Mapped[int] = mapped_column(Integer, default=0)
    total_comments: Mapped[int] = mapped_column(Integer, default=0)
    total_shares: Mapped[int] = mapped_column(Integer, default=0)
    avg_watch_time: Mapped[float] = mapped_column(Float, default=0.0)
    engagement_rate: Mapped[float] = mapped_column(Float, default=0.0)
    ranking_points: Mapped[float] = mapped_column(Float, default=0.0)
    consistency_score: Mapped[float] = mapped_column(Float, default=0.0)
    speed_score: Mapped[float] = mapped_column(Float, default=0.0)
    smoothness_score: Mapped[float] = mapped_column(Float, default=0.0)
    precision_score: Mapped[float] = mapped_column(Float, default=0.0)


class RiderCV(Base):
    __tablename__ = "rider_cvs"

    rider_id: Mapped[str] = mapped_column(
        UUID(as_uuid=False), ForeignKey("rider_profiles.id"), unique=True, nullable=False
    )
    full_name: Mapped[str] = mapped_column(String(255), nullable=False)
    email: Mapped[str | None] = mapped_column(String(255), nullable=True)
    phone: Mapped[str | None] = mapped_column(String(50), nullable=True)
    date_of_birth: Mapped[date | None] = mapped_column(Date, nullable=True)
    nationality: Mapped[str | None] = mapped_column(String(100), nullable=True)
    biography: Mapped[str | None] = mapped_column(Text, nullable=True)
    experience_years: Mapped[int] = mapped_column(Integer, default=0)
    achievements: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    equipment: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    sponsors_history: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    social_links: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    certifications: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    languages: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    is_public: Mapped[bool] = mapped_column(Boolean, default=True)


class RiderRanking(Base):
    __tablename__ = "rider_rankings"

    rider_id: Mapped[str] = mapped_column(
        UUID(as_uuid=False), ForeignKey("rider_profiles.id"), nullable=False
    )
    category: Mapped[str] = mapped_column(String(100), nullable=False)
    score: Mapped[float] = mapped_column(Float, nullable=False)
    rank: Mapped[int] = mapped_column(Integer, nullable=False)
    previous_rank: Mapped[int | None] = mapped_column(Integer, nullable=True)
    total_points: Mapped[float] = mapped_column(Float, nullable=False)
    trend: Mapped[str] = mapped_column(String(20), nullable=False)


class LeaderboardEntry(Base):
    __tablename__ = "leaderboard_entries"

    rider_id: Mapped[str] = mapped_column(
        UUID(as_uuid=False), ForeignKey("rider_profiles.id"), nullable=False
    )
    category: Mapped[str] = mapped_column(String(100), nullable=False)
    time_period: Mapped[str] = mapped_column(String(20), nullable=False)
    score: Mapped[float] = mapped_column(Float, nullable=False)
    rank: Mapped[int] = mapped_column(Integer, nullable=False)
    metadata: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
