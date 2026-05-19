from sqlalchemy import (Column, Integer, BigInteger, String, Float,
                         Boolean, DateTime, Text, JSON, Index,
                         UniqueConstraint, ForeignKey, Enum,
                         select, func, LargeBinary)
from sqlalchemy.dialects.postgresql import UUID, ARRAY, JSONB, INET, CIDR
from sqlalchemy.orm import relationship
import uuid

from app.core.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    username = Column(String(50), unique=True, nullable=False, index=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    display_name = Column(String(100))
    bio = Column(Text)
    avatar_url = Column(String(500))
    cover_url = Column(String(500))
    role = Column(String(30), default="user", index=True)
    is_verified = Column(Boolean, default=False)
    is_creator = Column(Boolean, default=False)
    is_moderator = Column(Boolean, default=False)
    follower_count = Column(Integer, default=0, index=True)
    following_count = Column(Integer, default=0)
    post_count = Column(Integer, default=0)
    video_count = Column(Integer, default=0)
    stream_count = Column(Integer, default=0)
    total_views = Column(BigInteger, default=0)
    website_url = Column(String(500))
    social_links = Column(JSONB)
    location = Column(String(200))
    language = Column(String(10), default="en")
    interests = Column(ARRAY(String))
    favorite_vehicles = Column(ARRAY(String))
    favorite_tracks = Column(ARRAY(String))
    tags = Column(ARRAY(String))
    last_login_ip = Column(INET)
    last_login_at = Column(DateTime(timezone=True))
    is_active = Column(Boolean, default=True)
    is_banned = Column(Boolean, default=False)
    email_verified_at = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(),
                        onupdate=func.now())

    posts = relationship("SocialPost", back_populates="user")
    notifications = relationship("Notification", back_populates="user")

    __table_args__ = (
        Index("idx_users_followers", "follower_count"),
        Index("idx_users_creator", "is_creator", "follower_count"),
        Index("idx_users_interest", "interests", postgresql_using="gin"),
    )

    def to_search_document(self) -> dict:
        return {
            "id": str(self.id),
            "username": self.username,
            "display_name": self.display_name or self.username,
            "bio": self.bio or "",
            "tags": self.tags or [],
            "follower_count": self.follower_count or 0,
            "following_count": self.following_count or 0,
            "post_count": self.post_count or 0,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class UserFollow(Base):
    __tablename__ = "user_follows"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    follower_id = Column(UUID(as_uuid=True),
                         ForeignKey("users.id", ondelete="CASCADE"))
    following_id = Column(UUID(as_uuid=True),
                          ForeignKey("users.id", ondelete="CASCADE"))
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    __table_args__ = (
        UniqueConstraint("follower_id", "following_id",
                         name="uq_user_follow"),
        Index("idx_user_follows_follower", "follower_id"),
        Index("idx_user_follows_following", "following_id"),
    )


class Notification(Base):
    __tablename__ = "notifications"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True),
                     ForeignKey("users.id", ondelete="CASCADE"))
    type = Column(String(50), nullable=False)
    title = Column(String(200))
    message = Column(Text)
    data = Column(JSONB)
    is_read = Column(Boolean, default=False)
    reference_type = Column(String(50))
    reference_id = Column(String(100))
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", back_populates="notifications")

    __table_args__ = (
        Index("idx_notifications_user_read", "user_id", "is_read", "created_at"),
        Index("idx_notifications_type", "user_id", "type"),
    )


class UserSession(Base):
    __tablename__ = "user_sessions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True),
                     ForeignKey("users.id", ondelete="CASCADE"))
    token = Column(String(500), unique=True, index=True)
    refresh_token = Column(String(500))
    ip_address = Column(INET)
    user_agent = Column(String(500))
    device_type = Column(String(50))
    device_fingerprint = Column(String(200))
    is_active = Column(Boolean, default=True)
    expires_at = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    last_activity = Column(DateTime(timezone=True))

    __table_args__ = (
        Index("idx_user_sessions_user", "user_id", "is_active"),
        Index("idx_user_sessions_token", "token"),
        Index("idx_user_sessions_expires", "expires_at"),
    )
