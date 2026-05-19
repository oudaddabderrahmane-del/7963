from sqlalchemy import (Column, Integer, BigInteger, String, Float,
                         Boolean, DateTime, Text, JSON, Index,
                         UniqueConstraint, ForeignKey, Enum,
                         select, func, SmallInteger)
from sqlalchemy.dialects.postgresql import UUID, ARRAY, JSONB, TSVECTOR
from sqlalchemy.orm import relationship
import uuid

from app.core.database import Base


class NewsArticle(Base):
    __tablename__ = "news_articles"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    title = Column(String(300), nullable=False, index=True)
    slug = Column(String(300), unique=True, index=True)
    summary = Column(String(500))
    content = Column(Text)
    source = Column(String(200), index=True)
    source_url = Column(String(500))
    source_id = Column(String(200))
    author = Column(String(200))
    category = Column(String(100), index=True)
    subcategory = Column(String(100))
    tags = Column(ARRAY(String), index=True)
    image_url = Column(String(500))
    image_alt = Column(String(200))
    video_url = Column(String(500))
    is_featured = Column(Boolean, default=False, index=True)
    is_breaking = Column(Boolean, default=False)
    is_sponsored = Column(Boolean, default=False)
    is_opinion = Column(Boolean, default=False)
    view_count = Column(Integer, default=0)
    like_count = Column(Integer, default=0)
    share_count = Column(Integer, default=0)
    comment_count = Column(Integer, default=0)
    reading_time_minutes = Column(SmallInteger)
    language = Column(String(10), default="en")
    search_vector = Column(TSVECTOR)
    published_at = Column(DateTime(timezone=True), index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(),
                        onupdate=func.now())

    __table_args__ = (
        Index("idx_news_published_category", "published_at", "category"),
        Index("idx_news_featured_breaking", "is_featured", "is_breaking"),
        Index("idx_news_source", "source", "published_at"),
        Index("idx_news_search_vector", "search_vector",
              postgresql_using="gin"),
        Index("idx_news_tags", "tags", postgresql_using="gin"),
    )

    def to_search_document(self) -> dict:
        return {
            "id": str(self.id),
            "title": self.title,
            "summary": self.summary or "",
            "content": self.content[:10000] if self.content else "",
            "source": self.source or "",
            "author": self.author or "",
            "category": self.category or "",
            "subcategory": self.subcategory or "",
            "tags": self.tags or [],
            "is_breaking": self.is_breaking,
            "is_opinion": self.is_opinion,
            "view_count": self.view_count or 0,
            "like_count": self.like_count or 0,
            "share_count": self.share_count or 0,
            "published_at": self.published_at.isoformat() if self.published_at else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class NewsSource(Base):
    __tablename__ = "news_sources"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(200), nullable=False)
    domain = Column(String(200), unique=True, index=True)
    feed_url = Column(String(500))
    api_endpoint = Column(String(500))
    api_key_required = Column(Boolean, default=False)
    category = Column(String(100))
    language = Column(String(10), default="en")
    is_active = Column(Boolean, default=True)
    last_fetched_at = Column(DateTime(timezone=True))
    fetch_interval_minutes = Column(Integer, default=15)
    reliability_score = Column(Float, default=0.5)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
