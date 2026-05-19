import hashlib
import json
from common_pkg.app.config import get_settings

_ai_cache: dict[str, tuple[float, object]] = {}
DEFAULT_TTL = 300


async def get_cached_result(key_prefix: str, params: dict, ttl: int = DEFAULT_TTL):
    cache_key = f"{key_prefix}:{hashlib.md5(json.dumps(params, sort_keys=True).encode()).hexdigest()}"
    import time
    from common_pkg.app.messaging.event_bus import get_redis
    try:
        redis = await get_redis()
        cached = await redis.get(cache_key)
        if cached:
            return json.loads(cached)
    except Exception:
        pass
    return None


async def set_cached_result(key_prefix: str, params: dict, result: object, ttl: int = DEFAULT_TTL):
    cache_key = f"{key_prefix}:{hashlib.md5(json.dumps(params, sort_keys=True).encode()).hexdigest()}"
    from common_pkg.app.messaging.event_bus import get_redis
    try:
        redis = await get_redis()
        await redis.setex(cache_key, ttl, json.dumps(result, default=str))
    except Exception:
        pass
