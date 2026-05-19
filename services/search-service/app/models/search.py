from datetime import datetime
from sqlalchemy import String, Integer, DateTime
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column
from common_pkg.database.base import Base


class SearchCache(Base):
    __tablename__ = "search_cache"

    query_hash: Mapped[str] = mapped_column(String(64), unique=True, nullable=False, index=True)
    results: Mapped[dict] = mapped_column(JSONB, nullable=False)
    entity_type: Mapped[str] = mapped_column(String(50), nullable=False)
    cached_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    ttl_seconds: Mapped[int] = mapped_column(Integer, default=60)

    def __repr__(self) -> str:
        return f"<SearchCache {self.query_hash}>"
