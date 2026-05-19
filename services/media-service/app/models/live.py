from datetime import datetime
from sqlalchemy import String, Integer, Float, Text, ForeignKey, BigInteger, Boolean
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column
from common_pkg.database.base import Base


class LiveStream(Base):
    __tablename__ = "live_streams"

    user_id: Mapped[str] = mapped_column(UUID(as_uuid=False), ForeignKey("users.id"), nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(500), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    stream_key: Mapped[str] = mapped_column(String(128), unique=True, nullable=False, index=True)
    status: Mapped[str] = mapped_column(String(20), default="idle", nullable=False)
    rtmp_url: Mapped[str] = mapped_column(String(500), nullable=True)
    hls_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    playback_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    dvr_enabled: Mapped[bool] = mapped_column(Boolean, default=True)
    dvr_duration: Mapped[int] = mapped_column(Integer, default=86400)
    recording_enabled: Mapped[bool] = mapped_column(Boolean, default=True)

    thumbnail_key: Mapped[str | None] = mapped_column(String(500), nullable=True)
    category: Mapped[str | None] = mapped_column(String(100), nullable=True)
    tags: Mapped[list | None] = mapped_column(JSONB, nullable=True)
    viewer_count: Mapped[int] = mapped_column(Integer, default=0)
    peak_viewers: Mapped[int] = mapped_column(Integer, default=0)
    total_watch_time: Mapped[float] = mapped_column(Float, default=0.0)
    like_count: Mapped[int] = mapped_column(BigInteger, default=0)
    chat_enabled: Mapped[bool] = mapped_column(Boolean, default=True)
    slow_mode: Mapped[bool] = mapped_column(Boolean, default=False)
    subscriber_only: Mapped[bool] = mapped_column(Boolean, default=False)

    bitrate: Mapped[int | None] = mapped_column(Integer, nullable=True)
    fps: Mapped[float | None] = mapped_column(Float, nullable=True)
    resolution: Mapped[str | None] = mapped_column(String(20), nullable=True)
    audio_bitrate: Mapped[int | None] = mapped_column(Integer, nullable=True)

    started_at: Mapped[datetime | None] = mapped_column(nullable=True)
    ended_at: Mapped[datetime | None] = mapped_column(nullable=True)
    scheduled_at: Mapped[datetime | None] = mapped_column(nullable=True)
    created_at: Mapped[datetime] = mapped_column(default=datetime.utcnow)

    def __repr__(self) -> str:
        return f"<LiveStream {self.title} ({self.status})>"


class LiveClip(Base):
    __tablename__ = "live_clips"

    stream_id: Mapped[str] = mapped_column(UUID(as_uuid=False), ForeignKey("live_streams.id"), nullable=False, index=True)
    user_id: Mapped[str] = mapped_column(UUID(as_uuid=False), ForeignKey("users.id"), nullable=False)
    title: Mapped[str] = mapped_column(String(500), nullable=False)
    start_time: Mapped[float] = mapped_column(Float, nullable=False)
    end_time: Mapped[float] = mapped_column(Float, nullable=False)
    duration: Mapped[float] = mapped_column(Float, nullable=False)
    storage_key: Mapped[str] = mapped_column(String(500), nullable=True)
    thumbnail_key: Mapped[str | None] = mapped_column(String(500), nullable=True)
    status: Mapped[str] = mapped_column(String(20), default="processing")
    view_count: Mapped[int] = mapped_column(BigInteger, default=0)

    created_at: Mapped[datetime] = mapped_column(default=datetime.utcnow)


class StreamEvent(Base):
    __tablename__ = "stream_events"

    stream_id: Mapped[str] = mapped_column(UUID(as_uuid=False), ForeignKey("live_streams.id"), nullable=False, index=True)
    event_type: Mapped[str] = mapped_column(String(50), nullable=False)
    payload: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    occurred_at: Mapped[datetime] = mapped_column(default=datetime.utcnow)
