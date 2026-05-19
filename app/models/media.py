from sqlalchemy import (Column, Integer, String, Float, Boolean, DateTime,
                         Text, BigInteger, ForeignKey, func)
from sqlalchemy.dialects.postgresql import UUID, JSONB, ARRAY
from sqlalchemy.orm import relationship
import uuid

from app.core.database import Base


class MediaFile(Base):
    __tablename__ = "media_files"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    original_filename = Column(String(500), nullable=False)
    storage_path = Column(String(1000), nullable=False)
    file_type = Column(String(20), nullable=False, index=True)
    mime_type = Column(String(100))
    file_size_bytes = Column(BigInteger, default=0)
    duration_seconds = Column(Float)
    width = Column(Integer)
    height = Column(Integer)
    fps = Column(Float)
    bitrate = Column(Integer)
    checksum = Column(String(64))
    is_processed = Column(Boolean, default=False)
    processing_status = Column(String(30), default="pending")
    processing_error = Column(Text)
    thumbnail_path = Column(String(1000))
    thumbnail_small_path = Column(String(1000))
    metadata_json = Column(JSONB, default=dict)
    is_public = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    user = relationship("User")
    variants = relationship("MediaVariant", back_populates="media", cascade="all, delete-orphan")

    __table_args__ = (
        Index("idx_media_user", "user_id", "created_at"),
        Index("idx_media_type_status", "file_type", "processing_status"),
        Index("idx_media_processed", "is_processed", "created_at"),
    )


class MediaVariant(Base):
    __tablename__ = "media_variants"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    media_id = Column(UUID(as_uuid=True), ForeignKey("media_files.id", ondelete="CASCADE"), nullable=False)
    variant_type = Column(String(30), nullable=False)
    storage_path = Column(String(1000), nullable=False)
    width = Column(Integer)
    height = Column(Integer)
    bitrate = Column(Integer)
    file_size_bytes = Column(BigInteger, default=0)
    codec = Column(String(50))
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    media = relationship("MediaFile", back_populates="variants")

    __table_args__ = (
        Index("idx_media_variant_media", "media_id", "variant_type"),
    )


from sqlalchemy import Index  # noqa: E811


class ContentScore(Base):
    __tablename__ = "content_scores"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    content_id = Column(String(100), nullable=False, index=True)
    content_type = Column(String(30), nullable=False, index=True)
    feed_score = Column(Float, default=0.0, index=True)
    engagement_score = Column(Float, default=0.0)
    watch_time_score = Column(Float, default=0.0)
    relevance_score = Column(Float, default=0.0)
    rider_boost_score = Column(Float, default=0.0)
    trending_velocity = Column(Float, default=0.0)
    virality_score = Column(Float, default=0.0)
    is_viral = Column(Boolean, default=False)
    score_updated_at = Column(DateTime(timezone=True), server_default=func.now())
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    __table_args__ = (
        Index("idx_content_score_type_score", "content_type", "feed_score"),
        Index("idx_content_score_viral", "is_viral", "virality_score"),
        Index("idx_content_score_content", "content_id", "content_type", unique=True),
    )


class EngagementSignal(Base):
    __tablename__ = "engagement_signals"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    content_id = Column(String(100), nullable=False, index=True)
    content_type = Column(String(30), nullable=False)
    signal_type = Column(String(30), nullable=False, index=True)
    signal_value = Column(Float, default=1.0)
    session_id = Column(String(100))
    metadata_json = Column(JSONB, default=dict)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    __table_args__ = (
        Index("idx_engagement_user_content", "user_id", "content_id", "signal_type"),
        Index("idx_engagement_content_time", "content_id", "created_at"),
        Index("idx_engagement_type_time", "signal_type", "created_at"),
    )
