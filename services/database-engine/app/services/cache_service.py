import logging
import pickle
from typing import Any, Callable, List

from app.config import settings

logger = logging.getLogger(__name__)


class CacheService:
    def __init__(self, redis_client) -> None:
        self._redis = redis_client
        self._hits = 0
        self._misses = 0

    def get(self, key: str) -> Any | None:
        try:
            data = self._redis.get(key)
            if data is not None:
                self._hits += 1
                return pickle.loads(data)
            self._misses += 1
            return None
        except Exception as exc:
            logger.warning("Cache GET error for key=%s: %s", key, exc)
            return None

    def set(self, key: str, value: Any, ttl: int = 3600) -> None:
        try:
            data = pickle.dumps(value)
            self._redis.setex(key, ttl, data)
        except Exception as exc:
            logger.warning("Cache SET error for key=%s: %s", key, exc)

    def delete(self, key: str) -> None:
        try:
            self._redis.delete(key)
        except Exception as exc:
            logger.warning("Cache DELETE error for key=%s: %s", key, exc)

    def get_or_compute(self, key: str, compute_func: Callable[[], Any], ttl: int = 3600) -> Any:
        cached = self.get(key)
        if cached is not None:
            return cached
        value = compute_func()
        self.set(key, value, ttl)
        return value

    def invalidate_pattern(self, pattern: str) -> None:
        cursor = 0
        try:
            while True:
                cursor, keys = self._redis.scan(cursor=cursor, match=pattern, count=100)
                if keys:
                    self._redis.delete(*keys)
                if cursor == 0:
                    break
        except Exception as exc:
            logger.warning("Cache invalidate pattern error: %s", exc)

    def get_hot_cache(self, key: str) -> Any | None:
        hot_key = f"hot:{key}"
        return self.get(hot_key)

    def set_hot_cache(self, key: str, value: Any) -> None:
        hot_key = f"hot:{key}"
        self.set(hot_key, value, ttl=settings.HOT_CACHE_TTL_SECONDS)

    def get_stats(self) -> dict:
        total = self._hits + self._misses
        ratio = self._hits / total if total > 0 else 0.0
        return {
            "hits": self._hits,
            "misses": self._misses,
            "hit_ratio": round(ratio, 4),
        }
