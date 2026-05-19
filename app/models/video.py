from sqlalchemy import (Column, Integer, BigInteger, String, Float,
                         Boolean, DateTime, Text, JSON, Index,
                         UniqueConstraint, ForeignKey, Enum,
                         select, func, Numeric, SmallInteger)
from sqlalchemy.dialects.postgresql import UUID, ARRAY, JSONB, TSVECTOR
from sqlalchemy.orm import relationship
import uuid

from app.core.database import Base


class Video(Base):
    __tablename__ = "videos"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    title = Column(String(300), nullable=False, index=True)
    description = Column(Text)
    video_url = Column(String(500))
    thumbnail_url = Column(String(500))
    duration_seconds = Column(Integer)
    file_size_bytes = Column(BigInteger)
    width = Column(Integer)
    height = Column(Integer)
    fps = Column(Float)
    codec = Column(String(30))
    category = Column(String(100), index=True)
    tags = Column(ARRAY(String))
    is_short = Column(Boolean, default=False, index=True)
    is_livestream_recording = Column(Boolean, default=False)
    view_count = Column(BigInteger, default=0, index=True)
    like_count = Column(Integer, default=0)
    dislike_count = Column(Integer, default=0)
    comment_count = Column(Integer, default=0)
    share_count = Column(Integer, default=0)
    save_count = Column(Integer, default=0)
    uploader_id = Column(UUID(as_uuid=True),
                          ForeignKey("users.id", ondelete="CASCADE"))
    uploader_name = Column(String(200))
    vehicle_id = Column(UUID(as_uuid=True),
                        ForeignKey("vehicles.id", ondelete="SET NULL"),
                        nullable=True)
    track_id = Column(UUID(as_uuid=True),
                      ForeignKey("tracks.id", ondelete="SET NULL"),
                      nullable=True)
    language = Column(String(10), default="en")
    is_mature = Column(Boolean, default=False)
    is_featured = Column(Boolean, default=False)
    is_verified = Column(Boolean, default=False)
    engagement_score = Column(Float, default=0.0, index=True)
    search_vector = Column(TSVECTOR)
    is_active = Column(Boolean, default=True)
    published_at = Column(DateTime(timezone=True), server_default=func.now())
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(),
                        onupdate=func.now())

    __table_args__ = (
        Index("idx_videos_uploader", "uploader_id", "published_at"),
        Index("idx_videos_category_views", "category", "view_count"),
        Index("idx_videos_short_viral", "is_short", "view_count", "engagement_score"),
        Index("idx_videos_search_vector", "search_vector",
              postgresql_using="gin"),
        Index("idx_videos_engagement", "engagement_score", "view_count"),
        Index("idx_videos_published", "published_at"),
    )

    def to_search_document(self) -> dict:
        return {
            "id": str(self.id),
            "title": self.title,
            "description": self.description or "",
            "tags": self.tags or [],
            "category": self.category or "",
            "duration": self.duration_seconds or 0,
            "view_count": self.view_count or 0,
            "like_count": self.like_count or 0,
            "comment_count": self.comment_count or 0,
            "share_count": self.share_count or 0,
            "uploader_id": str(self.uploader_id) if self.uploader_id else None,
            "is_livestream": self.is_livestream_recording,
            "is_short": self.is_short,
            "created_at": self.published_at.isoformat() if self.published_at else None,
        }


class VideoComment(Base):
    __tablename__ = "video_comments"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    video_id = Column(UUID(as_uuid=True),
                      ForeignKey("videos.id", ondelete="CASCADE"))
    user_id = Column(UUID(as_uuid=True),
                     ForeignKey("users.id", ondelete="SET NULL"))
    username = Column(String(100))
    content = Column(Text, nullable=False)
    parent_id = Column(UUID(as_uuid=True),
                       ForeignKey("video_comments.id"),
                       nullable=True)
    like_count = Column(Integer, default=0)
    dislike_count = Column(Integer, default=0)
    reply_count = Column(Integer, default=0)
    is_pinned = Column(Boolean, default=False)
    is_edited = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    replies = relationship("VideoComment", backref="parent",
                           remote_side=[id], lazy="selectin")

    __table_args__ = (
        Index("idx_video_comments_video", "video_id", "created_at"),
        Index("idx_video_comments_parent", "parent_id"),
    )
