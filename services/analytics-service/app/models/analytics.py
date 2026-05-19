import uuid
from datetime import datetime
from sqlalchemy import (
    Column, String, Integer, Float, DateTime, ForeignKey, Text, Enum, BigInteger
)
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.sql import func, text
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()


class AnalyticsEvent(Base):
    __tablename__ = "analytics_events"

    id = Column(UUID(as_uuid=True), primary_key=True, server_default=text("gen_random_uuid()"))
    user_id = Column(UUID(as_uuid=True), nullable=False, index=True)
    video_id = Column(UUID(as_uuid=True), nullable=True, index=True)
    event_type = Column(String(50), nullable=False, index=True)
    metadata = Column(JSONB, default={}, server_default=text("'{}'::jsonb"))
    device_type = Column(String(50), nullable=True)
    browser = Column(String(50), nullable=True)
    os = Column(String(50), nullable=True)
    country = Column(String(100), nullable=True)
    city = Column(String(100), nullable=True)
    ip_address = Column(String(45), nullable=True)
    user_agent = Column(Text, nullable=True)
    referrer = Column(String(500), nullable=True)
    session_id = Column(String(128), nullable=True, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False, index=True)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)


class VideoRetention(Base):
    __tablename__ = "video_retention"

    id = Column(UUID(as_uuid=True), primary_key=True, server_default=text("gen_random_uuid()"))
    video_id = Column(UUID(as_uuid=True), nullable=False, index=True)
    user_id = Column(UUID(as_uuid=True), nullable=False)
    watch_start = Column(DateTime(timezone=True), nullable=False)
    watch_end = Column(DateTime(timezone=True), nullable=True)
    watch_duration = Column(Float, nullable=False, default=0.0)
    completion_percentage = Column(Float, nullable=False, default=0.0)
    dropped_at_second = Column(Float, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)


class AudienceDemographic(Base):
    __tablename__ = "audience_demographics"

    id = Column(UUID(as_uuid=True), primary_key=True, server_default=text("gen_random_uuid()"))
    video_id = Column(UUID(as_uuid=True), nullable=True, index=True)
    user_id = Column(UUID(as_uuid=True), nullable=True, index=True)
    age_range = Column(String(20), nullable=True)
    gender = Column(String(20), nullable=True)
    country = Column(String(100), nullable=True)
    city = Column(String(100), nullable=True)
    device_type = Column(String(50), nullable=True)
    browser = Column(String(50), nullable=True)
    os = Column(String(50), nullable=True)
    count = Column(Integer, nullable=False, default=0)
    percentage = Column(Float, nullable=False, default=0.0)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)


class RevenueAnalytics(Base):
    __tablename__ = "revenue_analytics"

    id = Column(UUID(as_uuid=True), primary_key=True, server_default=text("gen_random_uuid()"))
    user_id = Column(UUID(as_uuid=True), nullable=False, index=True)
    date = Column(DateTime(timezone=True), nullable=False, index=True)
    total_revenue = Column(Float, nullable=False, default=0.0)
    ad_revenue = Column(Float, nullable=False, default=0.0)
    subscription_revenue = Column(Float, nullable=False, default=0.0)
    donation_revenue = Column(Float, nullable=False, default=0.0)
    sponsorship_revenue = Column(Float, nullable=False, default=0.0)
    affiliate_revenue = Column(Float, nullable=False, default=0.0)
    rpm = Column(Float, nullable=False, default=0.0)
    cpm = Column(Float, nullable=False, default=0.0)
    views = Column(Integer, nullable=False, default=0)
    monetized_views = Column(Integer, nullable=False, default=0)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)


class LiveAnalytics(Base):
    __tablename__ = "live_analytics"

    id = Column(UUID(as_uuid=True), primary_key=True, server_default=text("gen_random_uuid()"))
    stream_id = Column(UUID(as_uuid=True), nullable=False, index=True)
    viewer_count_peak = Column(Integer, nullable=False, default=0)
    viewer_count_avg = Column(Float, nullable=False, default=0.0)
    watch_time_total = Column(BigInteger, nullable=False, default=0)
    likes = Column(Integer, nullable=False, default=0)
    comments = Column(Integer, nullable=False, default=0)
    shares = Column(Integer, nullable=False, default=0)
    duration_seconds = Column(Integer, nullable=False, default=0)
    dropped_frames = Column(Integer, nullable=False, default=0)
    bitrate_avg = Column(Float, nullable=False, default=0.0)
    stream_health_score = Column(Float, nullable=False, default=1.0)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)


class CreatorDailyMetrics(Base):
    __tablename__ = "creator_daily_metrics"

    id = Column(UUID(as_uuid=True), primary_key=True, server_default=text("gen_random_uuid()"))
    user_id = Column(UUID(as_uuid=True), nullable=False, index=True)
    date = Column(DateTime(timezone=True), nullable=False, index=True)
    total_views = Column(Integer, nullable=False, default=0)
    unique_viewers = Column(Integer, nullable=False, default=0)
    watch_time = Column(Float, nullable=False, default=0.0)
    subscribers_gained = Column(Integer, nullable=False, default=0)
    subscribers_lost = Column(Integer, nullable=False, default=0)
    likes = Column(Integer, nullable=False, default=0)
    comments = Column(Integer, nullable=False, default=0)
    shares = Column(Integer, nullable=False, default=0)
    engagement_rate = Column(Float, nullable=False, default=0.0)
    ctr = Column(Float, nullable=False, default=0.0)
    revenue = Column(Float, nullable=False, default=0.0)
    revenue_breakdown = Column(JSONB, default={}, server_default=text("'{}'::jsonb"))
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
