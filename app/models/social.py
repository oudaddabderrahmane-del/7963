from sqlalchemy import (Column, Integer, BigInteger, String, Float,
                         Boolean, DateTime, Text, JSON, Index,
                         UniqueConstraint, ForeignKey, Enum,
                         select, func, SmallInteger)
from sqlalchemy.dialects.postgresql import UUID, ARRAY, JSONB, TSVECTOR
from sqlalchemy.orm import relationship
import uuid

from app.core.database import Base


class SocialPost(Base):
    __tablename__ = "social_posts"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True),
                     ForeignKey("users.id", ondelete="CASCADE"))
    content = Column(Text)
    media_urls = Column(ARRAY(String))
    media_types = Column(ARRAY(String))
    post_type = Column(String(30), default="post", index=True)
    visibility = Column(String(20), default="public")
    tags = Column(ARRAY(String))
    mention_user_ids = Column(ARRAY(String))
    like_count = Column(Integer, default=0)
    comment_count = Column(Integer, default=0)
    share_count = Column(Integer, default=0)
    save_count = Column(Integer, default=0)
    view_count = Column(Integer, default=0)
    engagement_score = Column(Float, default=0.0, index=True)
    is_pinned = Column(Boolean, default=False)
    is_sponsored = Column(Boolean, default=False)
    is_edited = Column(Boolean, default=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(),
                        onupdate=func.now())

    user = relationship("User", back_populates="posts")
    comments = relationship("SocialComment", back_populates="post")

    __table_args__ = (
        Index("idx_social_posts_user_time", "user_id", "created_at"),
        Index("idx_social_posts_type_visibility", "post_type", "visibility"),
        Index("idx_social_posts_engagement", "engagement_score", "created_at"),
        Index("idx_social_posts_created", "created_at"),
    )

    def to_search_document(self) -> dict:
        return {
            "id": str(self.id),
            "user_id": str(self.user_id) if self.user_id else None,
            "content": self.content or "",
            "post_type": self.post_type or "post",
            "tags": self.tags or [],
            "like_count": self.like_count or 0,
            "comment_count": self.comment_count or 0,
            "share_count": self.share_count or 0,
            "engagement_score": self.engagement_score or 0.0,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class SocialComment(Base):
    __tablename__ = "social_comments"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    post_id = Column(UUID(as_uuid=True),
                     ForeignKey("social_posts.id", ondelete="CASCADE"))
    user_id = Column(UUID(as_uuid=True),
                     ForeignKey("users.id", ondelete="SET NULL"))
    content = Column(Text, nullable=False)
    parent_id = Column(UUID(as_uuid=True),
                       ForeignKey("social_comments.id"),
                       nullable=True)
    like_count = Column(Integer, default=0)
    reply_count = Column(Integer, default=0)
    is_pinned = Column(Boolean, default=False)
    is_edited = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    post = relationship("SocialPost", back_populates="comments")
    replies = relationship("SocialComment", backref="parent",
                           remote_side=[id], lazy="selectin")

    __table_args__ = (
        Index("idx_social_comments_post", "post_id", "created_at"),
        Index("idx_social_comments_parent", "parent_id"),
    )


class SocialLike(Base):
    __tablename__ = "social_likes"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True),
                     ForeignKey("users.id", ondelete="CASCADE"))
    target_type = Column(String(30))
    target_id = Column(String(100))
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    __table_args__ = (
        UniqueConstraint("user_id", "target_type", "target_id",
                         name="uq_social_like"),
        Index("idx_social_likes_target", "target_type", "target_id"),
    )
