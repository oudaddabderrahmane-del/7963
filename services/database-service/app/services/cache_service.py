import json
import logging
from typing import Any
import redis.asyncio as aioredis
from app.config import settings

logger = logging.getLogger("cache_service")


class CacheService:
    def __init__(self):
        self._client: aioredis.Redis | None = None
        self._enabled = True

    async def get_client(self) -> aioredis.Redis:
        if self._client is None:
            try:
                self._client = aioredis.from_url(
                    settings.REDIS_URL,
                    decode_responses=True,
                    socket_connect_timeout=2,
                    socket_timeout=2,
                )
                await self._client.ping()
            except Exception as e:
                logger.warning("Redis unavailable, cache disabled: %s", e)
                self._enabled = False
                self._client = None
        return self._client

    async def get(self, key: str) -> Any | None:
        if not self._enabled:
            return None
        try:
            client = await self.get_client()
            data = await client.get(key)
            return json.loads(data) if data else None
        except Exception as e:
            logger.debug("Cache get %s failed: %s", key, e)
            return None

    async def set(self, key: str, value: Any, ttl: int | None = None) -> None:
        if not self._enabled:
            return
        ttl = ttl or settings.CACHE_TTL
        try:
            client = await self.get_client()
            await client.setex(key, ttl, json.dumps(value, default=str))
        except Exception as e:
            logger.debug("Cache set %s failed: %s", key, e)

    async def delete(self, key: str) -> None:
        if not self._enabled:
            return
        try:
            client = await self.get_client()
            await client.delete(key)
        except Exception as e:
            logger.debug("Cache delete %s failed: %s", key, e)

    async def delete_pattern(self, pattern: str) -> None:
        if not self._enabled:
            return
        try:
            client = await self.get_client()
            keys = await client.keys(pattern)
            if keys:
                await client.delete(*keys)
        except Exception as e:
            logger.debug("Cache delete pattern %s failed: %s", pattern, e)

    async def refresh_popular_models(self, models: list[dict]) -> None:
        await self.set("popular:models", models, ttl=300)

    async def refresh_top_companies(self, companies: list[dict]) -> None:
        await self.set("top:companies", companies, ttl=300)

    async def refresh_trending_tracks(self, tracks: list[dict]) -> None:
        await self.set("trending:tracks", tracks, ttl=300)

    async def refresh_search_suggestions(self, suggestions: list[str]) -> None:
        await self.set("search:suggestions", suggestions, ttl=300)

    async def get_popular_models(self) -> list[dict] | None:
        return await self.get("popular:models")

    async def get_top_companies(self) -> list[dict] | None:
        return await self.get("top:companies")

    async def get_trending_tracks(self) -> list[dict] | None:
        return await self.get("trending:tracks")

    async def get_search_suggestions(self) -> list[str] | None:
        return await self.get("search:suggestions")

    async def clear_all(self) -> None:
        await self.delete_pattern("*")
        logger.info("Cache cleared")

    async def warm(self, db_service) -> None:
        from common_pkg.models.vehicles import Company, VehicleModel, Track
        from sqlalchemy import select, func
        from common_pkg.database.session import async_session_maker

        async with async_session_maker() as session:
            pop_q = select(VehicleModel).where(VehicleModel.is_active == True).order_by(VehicleModel.horsepower.desc().nullslast()).limit(20)
            pop = (await session.execute(pop_q)).scalars().all()
            if pop:
                await self.refresh_popular_models([m.to_dict() for m in pop])

            top_q = select(Company).where(Company.is_active == True).order_by(Company.name.asc()).limit(20)
            top = (await session.execute(top_q)).scalars().all()
            if top:
                await self.refresh_top_companies([c.to_dict() for c in top])

            tr_q = select(Track).where(Track.is_active == True).order_by(Track.name.asc()).limit(20)
            tr = (await session.execute(tr_q)).scalars().all()
            if tr:
                await self.refresh_trending_tracks([t.to_dict() for t in tr])

        logger.info("Cache warmed with fresh data")


cache_service = CacheService()
