from datetime import datetime
from sqlalchemy import String, Integer, Float, Text, ForeignKey, BigInteger, Enum as SAEnum
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column
from common_pkg.database.base import Base
import enum


class MediaStatus(str, enum.Enum):
    UPLOADING = "uploading"
    UPLOADED = "uploaded"
    PROCESSING = "processing"
    READY = "ready"
    FAILED = "failed"
    DELETED = "deleted"


class MediaType(str, enum.Enum):
    VIDEO = "video"
    SHORT = "short"
    IMAGE = "image"
    AUDIO = "audio"


class MediaFile(Base):
    __tablename__ = "media_files"

    user_id: Mapped[str] = mapped_column(UUID(as_uuid=False), ForeignKey("users.id"), nullable=False, index=True)
    file_name: Mapped[str] = mapped_column(String(500), nullable=False)
    file_size: Mapped[int] = mapped_column(BigInteger, nullable=False)
    mime_type: Mapped[str] = mapped_column(String(100), nullable=False)
    media_type: Mapped[str] = mapped_column(String(20), default=MediaType.VIDEO.value, nullable=False)
    original_url: Mapped[str] = mapped_column(Text, nullable=False)
    storage_key: Mapped[str] = mapped_column(String(500), nullable=False)
    status: Mapped[str] = mapped_column(String(20), default=MediaStatus.UPLOADING.value, nullable=False, index=True)
    processing_progress: Mapped[float] = mapped_column(Float, default=0.0)

    duration_seconds: Mapped[float | None] = mapped_column(Float, nullable=True)
    width: Mapped[int | None] = mapped_column(Integer, nullable=True)
    height: Mapped[int | None] = mapped_column(Integer, nullable=True)
    fps: Mapped[float | None] = mapped_column(Float, nullable=True)
    bitrate: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    codec: Mapped[str | None] = mapped_column(String(50), nullable=True)
    audio_codec: Mapped[str | None] = mapped_column(String(50), nullable=True)
    audio_bitrate: Mapped[int | None] = mapped_column(Integer, nullable=True)

    thumbnail_key: Mapped[str | None] = mapped_column(String(500), nullable=True)
    hls_playlist_key: Mapped[str | None] = mapped_column(String(500), nullable=True)
    dash_manifest_key: Mapped[str | None] = mapped_column(String(500), nullable=True)
    master_playlist_key: Mapped[str | None] = mapped_column(String(500), nullable=True)

    title: Mapped[str | None] = mapped_column(String(500), nullable=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    metadata_json: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    moderation_status: Mapped[str | None] = mapped_column(String(20), nullable=True)
    view_count: Mapped[int] = mapped_column(BigInteger, default=0)
    upload_session_id: Mapped[str | None] = mapped_column(UUID(as_uuid=False), nullable=True)

    created_at: Mapped[datetime] = mapped_column(default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self) -> str:
        return f"<MediaFile {self.file_name} ({self.media_type}) [{self.status}]>"


class VideoVariant(Base):
    __tablename__ = "video_variants"

    media_id: Mapped[str] = mapped_column(UUID(as_uuid=False), ForeignKey("media_files.id"), nullable=False, index=True)
    variant_type: Mapped[str] = mapped_column(String(50), nullable=False)
    url: Mapped[str] = mapped_column(Text, nullable=False)
    storage_key: Mapped[str] = mapped_column(String(500), nullable=False)
    width: Mapped[int | None] = mapped_column(Integer, nullable=True)
    height: Mapped[int | None] = mapped_column(Integer, nullable=True)
    bitrate: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    file_size: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    format: Mapped[str | None] = mapped_column(String(20), default="hls")
    status: Mapped[str] = mapped_column(String(20), default="processing", nullable=False)

    created_at: Mapped[datetime] = mapped_column(default=datetime.utcnow)

    def __repr__(self) -> str:
        return f"<VideoVariant {self.variant_type} for {self.media_id}>"


class VideoAnalytics(Base):
    __tablename__ = "video_analytics"

    media_id: Mapped[str] = mapped_column(UUID(as_uuid=False), ForeignKey("media_files.id"), nullable=False, index=True)
    total_views: Mapped[int] = mapped_column(BigInteger, default=0)
    unique_viewers: Mapped[int] = mapped_column(BigInteger, default=0)
    total_watch_time: Mapped[float] = mapped_column(Float, default=0.0)
    average_view_duration: Mapped[float] = mapped_column(Float, default=0.0)
    completion_rate: Mapped[float] = mapped_column(Float, default=0.0)
    peak_concurrent: Mapped[int] = mapped_column(Integer, default=0)
    likes: Mapped[int] = mapped_column(BigInteger, default=0)
    comments: Mapped[int] = mapped_column(BigInteger, default=0)
    shares: Mapped[int] = mapped_column(BigInteger, default=0)

    updated_at: Mapped[datetime] = mapped_column(default=datetime.utcnow, onupdate=datetime.utcnow)
