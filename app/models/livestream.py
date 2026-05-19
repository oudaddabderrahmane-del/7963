from sqlalchemy import (Column, Integer, BigInteger, String, Float,
                         Boolean, DateTime, Text, JSON, Index,
                         UniqueConstraint, ForeignKey, Enum,
                         select, func, Numeric, SmallInteger)
from sqlalchemy.dialects.postgresql import UUID, ARRAY, JSONB
from sqlalchemy.orm import relationship
from sqlalchemy.ext.hybrid import hybrid_property
import uuid

from app.core.database import Base


class LiveStream(Base):
    __tablename__ = "livestreams"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    title = Column(String(300), nullable=False, index=True)
    description = Column(Text)
    stream_key = Column(String(100), unique=True, index=True)
    stream_url = Column(String(500))
    playback_url = Column(String(500))
    status = Column(String(30), default="offline", index=True)
    category = Column(String(100), index=True)
    tags = Column(ARRAY(String))
    thumbnail_url = Column(String(500))
    viewer_count = Column(Integer, default=0, index=True)
    peak_viewer_count = Column(Integer, default=0)
    total_views = Column(BigInteger, default=0)
    like_count = Column(Integer, default=0)
    share_count = Column(Integer, default=0)
    duration_seconds = Column(Integer, default=0)
    is_featured = Column(Boolean, default=False)
    is_monetized = Column(Boolean, default=False)
    chat_enabled = Column(Boolean, default=True)
    recording_enabled = Column(Boolean, default=True)
    streamer_id = Column(UUID(as_uuid=True),
                         ForeignKey("users.id", ondelete="CASCADE"))
    streamer_name = Column(String(200))
    track_id = Column(UUID(as_uuid=True),
                      ForeignKey("tracks.id", ondelete="SET NULL"),
                      nullable=True)
    vehicle_id = Column(UUID(as_uuid=True),
                        ForeignKey("vehicles.id", ondelete="SET NULL"),
                        nullable=True)
    game_title = Column(String(200))
    language = Column(String(10), default="en")
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    started_at = Column(DateTime(timezone=True))
    ended_at = Column(DateTime(timezone=True))
    scheduled_start = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(),
                        onupdate=func.now())

    track = relationship("Track", back_populates="events")

    __table_args__ = (
        Index("idx_livestreams_status_category", "status", "category"),
        Index("idx_livestreams_streamer", "streamer_id", "status"),
        Index("idx_livestreams_viewer_count", "viewer_count", "status"),
        Index("idx_livestreams_started", "started_at"),
    )

    def to_search_document(self) -> dict:
        return {
            "id": str(self.id),
            "title": self.title,
            "description": self.description or "",
            "tags": self.tags or [],
            "category": self.category or "",
            "status": self.status,
            "viewer_count": self.viewer_count or 0,
            "like_count": self.like_count or 0,
            "share_count": self.share_count or 0,
            "streamer_id": str(self.streamer_id) if self.streamer_id else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class LiveStreamChat(Base):
    __tablename__ = "livestream_chat_messages"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    stream_id = Column(UUID(as_uuid=True),
                       ForeignKey("livestreams.id", ondelete="CASCADE"))
    user_id = Column(UUID(as_uuid=True),
                     ForeignKey("users.id", ondelete="SET NULL"))
    username = Column(String(100))
    message = Column(Text, nullable=False)
    is_moderator = Column(Boolean, default=False)
    is_subscriber = Column(Boolean, default=False)
    is_highlighted = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    __table_args__ = (
        Index("idx_chat_stream_time", "stream_id", "created_at"),
    )
