from sqlalchemy import Column, String, Text, Integer, Float, ForeignKey
from common_pkg.app.database.base import Base


class VideoPost(Base):
    __tablename__ = "video_posts"

    user_id = Column(String(36), ForeignKey("users.id"), nullable=False, index=True)
    title = Column(String(500), nullable=False)
    description = Column(Text, nullable=True)
    video_url = Column(Text, nullable=False)
    thumbnail_url = Column(Text, nullable=True)
    duration = Column(String(20), nullable=True)
    video_type = Column(String(20), nullable=False, default="short")
    views = Column(Integer, default=0)
    likes = Column(Integer, default=0)
    comments_count = Column(Integer, default=0)


class VideoLike(Base):
    __tablename__ = "video_likes"

    video_id = Column(String(36), ForeignKey("video_posts.id"), nullable=False, index=True)
    user_id = Column(String(36), ForeignKey("users.id"), nullable=False)


class VideoComment(Base):
    __tablename__ = "video_comments"

    video_id = Column(String(36), ForeignKey("video_posts.id"), nullable=False, index=True)
    user_id = Column(String(36), ForeignKey("users.id"), nullable=False)
    text = Column(Text, nullable=False)
    likes = Column(Integer, default=0)
