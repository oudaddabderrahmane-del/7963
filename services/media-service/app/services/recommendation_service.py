import json
import math
from datetime import datetime, timedelta
from typing import Any

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

try:
    from redis.asyncio import Redis
    redis_client = Redis.from_url("redis://redis:6379/0", decode_responses=True)
except Exception:
    redis_client = None

CACHE_TTL_FEED = 60
FEED_WEIGHTS = {
    "engagement": 0.30,
    "watch_time": 0.25,
    "interest_match": 0.20,
    "creator_boost": 0.10,
    "trending": 0.10,
    "location": 0.05,
}


class FeedRecommender:
    def __init__(self):
        self.weights = FEED_WEIGHTS

    async def _get_cached(self, key: str) -> Any | None:
        if not redis_client:
            return None
        try:
            data = await redis_client.get(key)
            return json.loads(data) if data else None
        except Exception:
            return None

    async def _set_cache(self, key: str, value: Any, ttl: int = CACHE_TTL_FEED):
        if not redis_client:
            return
        try:
            await redis_client.setex(key, ttl, json.dumps(value))
        except Exception:
            pass

    async def get_for_you_feed(self, user_id: str, page: int = 1, page_size: int = 20) -> list[dict]:
        cache_key = f"feed:for_you:{user_id}:{page}:{page_size}"
        cached = await self._get_cached(cache_key)
        if cached:
            return cached

        user_interests = await self._get_user_interests(user_id)
        following_ids = await self._get_following(user_id)

        from app.models.media import MediaFile
        query = select(MediaFile).where(
            MediaFile.status == "ready",
            MediaFile.media_type.in_(["video", "short"]),
        ).order_by(MediaFile.created_at.desc()).limit(200)

        from common_pkg.database.session import get_db
        async for db in get_db():
            result = await db.execute(query)
            items = result.scalars().all()

        scored = []
        for item in items:
            score = self._compute_score(item, user_id, user_interests, following_ids)
            if score > 0:
                scored.append((score, item))

        scored.sort(key=lambda x: x[0], reverse=True)

        feed = self._diversify(scored, page, page_size)
        await self._set_cache(cache_key, feed, 60)
        return feed

    async def get_trending_feed(self, page: int = 1, page_size: int = 20) -> list[dict]:
        cache_key = f"feed:trending:{page}:{page_size}"
        cached = await self._get_cached(cache_key)
        if cached:
            return cached

        from app.models.media import MediaFile, VideoAnalytics
        from common_pkg.database.session import get_db

        cutoff = datetime.utcnow() - timedelta(hours=48)

        async for db in get_db():
            result = await db.execute(
                select(MediaFile)
                .where(MediaFile.status == "ready", MediaFile.created_at >= cutoff)
                .order_by(MediaFile.view_count.desc())
                .limit(page_size)
                .offset((page - 1) * page_size)
            )
            items = result.scalars().all()

        feed = [
            {
                "id": str(item.id),
                "title": item.title or item.file_name,
                "type": item.media_type,
                "thumbnail": f"https://cdn.7963.com/{item.thumbnail_key}" if item.thumbnail_key else None,
                "views": item.view_count,
                "duration": item.duration_seconds,
                "created_at": item.created_at.isoformat() if item.created_at else None,
                "score": 0,
            }
            for item in items
        ]

        await self._set_cache(cache_key, feed, 120)
        return feed

    async def get_following_feed(self, user_id: str, page: int = 1, page_size: int = 20) -> list[dict]:
        following_ids = await self._get_following(user_id)
        if not following_ids:
            return []

        from app.models.media import MediaFile
        from common_pkg.database.session import get_db

        async for db in get_db():
            result = await db.execute(
                select(MediaFile)
                .where(
                    MediaFile.user_id.in_(following_ids),
                    MediaFile.status == "ready",
                )
                .order_by(MediaFile.created_at.desc())
                .limit(page_size)
                .offset((page - 1) * page_size)
            )
            items = result.scalars().all()

        return [
            {
                "id": str(item.id),
                "title": item.title or item.file_name,
                "type": item.media_type,
                "thumbnail": f"https://cdn.7963.com/{item.thumbnail_key}" if item.thumbnail_key else None,
                "user_id": item.user_id,
                "views": item.view_count,
                "duration": item.duration_seconds,
                "created_at": item.created_at.isoformat() if item.created_at else None,
            }
            for item in items
        ]

    async def get_motorsport_feed(self, page: int = 1, page_size: int = 20) -> list[dict]:
        return await self._get_category_feed("motorsport", page, page_size)

    async def get_nearby_feed(self, user_id: str, page: int = 1, page_size: int = 20) -> list[dict]:
        from app.models.media import MediaFile
        from common_pkg.database.session import get_db

        async for db in get_db():
            result = await db.execute(
                select(MediaFile)
                .where(MediaFile.status == "ready")
                .order_by(MediaFile.view_count.desc())
                .limit(page_size)
                .offset((page - 1) * page_size)
            )
            items = result.scalars().all()

        return [
            {
                "id": str(item.id),
                "title": item.title or item.file_name,
                "type": item.media_type,
                "thumbnail": f"https://cdn.7963.com/{item.thumbnail_key}" if item.thumbnail_key else None,
                "views": item.view_count,
                "duration": item.duration_seconds,
            }
            for item in items
        ]

    async def _get_category_feed(self, category: str, page: int, page_size: int) -> list[dict]:
        from app.models.media import MediaFile
        from common_pkg.database.session import get_db

        cache_key = f"feed:category:{category}:{page}:{page_size}"
        cached = await self._get_cached(cache_key)
        if cached:
            return cached

        async for db in get_db():
            from sqlalchemy.dialects.postgresql import JSONB
            result = await db.execute(
                select(MediaFile)
                .where(
                    MediaFile.status == "ready",
                    MediaFile.metadata_json["category"].as_string() == category,
                )
                .order_by(MediaFile.view_count.desc())
                .limit(page_size)
                .offset((page - 1) * page_size)
            )
            items = result.scalars().all()

        feed = [
            {
                "id": str(item.id), "title": item.title or item.file_name,
                "type": item.media_type, "views": item.view_count,
                "duration": item.duration_seconds,
                "thumbnail": f"https://cdn.7963.com/{item.thumbnail_key}" if item.thumbnail_key else None,
            }
            for item in items
        ]
        await self._set_cache(cache_key, feed, 120)
        return feed

    def _compute_score(
        self, item: Any, user_id: str,
        user_interests: list[str], following_ids: list[str],
    ) -> float:
        score = 0.0
        engagement = min(item.view_count / 10000, 1) * self.weights["engagement"]
        score += engagement

        watch_time = min((item.duration_seconds or 0) / 600, 1) * self.weights["watch_time"]
        score += watch_time

        if item.user_id in following_ids:
            score += self.weights["creator_boost"]

        recency_hours = (datetime.utcnow() - (item.created_at or datetime.utcnow())).total_seconds() / 3600
        recency_score = max(0, 1 - recency_hours / 72)
        score += recency_score * 0.1

        return score

    def _diversify(self, scored: list[tuple[float, Any]], page: int, page_size: int) -> list[dict]:
        seen_creators = set()
        diversified = []
        remaining = []

        for score, item in scored:
            if item.user_id not in seen_creators and len(diversified) < page_size * 2:
                diversified.append((score, item))
                seen_creators.add(item.user_id)
            else:
                remaining.append((score, item))

        diversified.extend(remaining)
        diversified.sort(key=lambda x: x[0], reverse=True)

        start = (page - 1) * page_size
        end = start + page_size
        page_items = diversified[start:end]

        return [
            {
                "id": str(item.id),
                "title": item.title or item.file_name,
                "type": item.media_type,
                "user_id": item.user_id,
                "thumbnail": f"https://cdn.7963.com/{item.thumbnail_key}" if item.thumbnail_key else None,
                "views": item.view_count,
                "duration": item.duration_seconds,
                "created_at": item.created_at.isoformat() if item.created_at else None,
                "score": round(score, 4),
            }
            for score, item in page_items
        ]

    async def _get_user_interests(self, user_id: str) -> list[str]:
        return []

    async def _get_following(self, user_id: str) -> list[str]:
        return []

    async def record_interaction(self, user_id: str, media_id: str, interaction_type: str) -> None:
        key = f"interactions:{user_id}"
        try:
            if redis_client:
                await redis_client.lpush(key, json.dumps({
                    "media_id": media_id,
                    "type": interaction_type,
                    "timestamp": datetime.utcnow().isoformat(),
                }))
                await redis_client.ltrim(key, 0, 499)
        except Exception:
            pass


feed_recommender = FeedRecommender()
