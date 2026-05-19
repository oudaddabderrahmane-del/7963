import json
import hashlib
from sqlalchemy import select, desc
from sqlalchemy.ext.asyncio import AsyncSession
from common_pkg.utils.helpers import paginate, now_utc, safe_float
from app.config import settings
from app.models.feed import ContentScore, EngagementSignal

try:
    from redis.asyncio import Redis
    redis_client = Redis.from_url(settings.REDIS_URL, decode_responses=True)
except Exception:
    redis_client = None

SCORING_CONFIG = {
    "engagement": 0.35,
    "watch_time": 0.25,
    "relevance": 0.20,
    "rider_boost": 0.10,
    "trending": 0.10,
}


def score_content(content: ContentScore) -> float:
    return (
        safe_float(content.engagement_score) * SCORING_CONFIG["engagement"]
        + safe_float(content.watch_time_score) * SCORING_CONFIG["watch_time"]
        + safe_float(content.relevance_score) * SCORING_CONFIG["relevance"]
        + safe_float(content.rider_boost_score) * SCORING_CONFIG["rider_boost"]
        + safe_float(content.trending_score) * SCORING_CONFIG["trending"]
    )


def _cache_key(user_id: str | None, feed_type: str, page: int) -> str:
    raw = f"feed:{user_id or 'anon'}:{feed_type}:{page}"
    return f"feed_cache:{hashlib.md5(raw.encode()).hexdigest()}"


async def _get_cached(key: str) -> dict | None:
    if not redis_client:
        return None
    try:
        data = await redis_client.get(key)
        return json.loads(data) if data else None
    except Exception:
        return None


async def _set_cache(key: str, data: dict, ttl: int = 60) -> None:
    if not redis_client:
        return
    try:
        await redis_client.setex(key, ttl, json.dumps(data, default=str))
    except Exception:
        pass


async def get_feed(
    db: AsyncSession,
    user_id: str | None,
    feed_type: str,
    page: int,
    page_size: int,
) -> dict:
    cache_key = _cache_key(user_id, feed_type, page)
    cached = await _get_cached(cache_key)
    if cached:
        return cached

    if feed_type == "trending":
        result = await get_trending(db, page, page_size)
    elif feed_type == "latest":
        result = await get_latest(db, page, page_size)
    elif feed_type == "following":
        result = await get_following(db, user_id, page, page_size)
    elif feed_type == "viral":
        result = await get_viral(db, page, page_size)
    else:
        result = await get_trending(db, page, page_size)

    await _set_cache(cache_key, result)
    return result


async def get_trending(db: AsyncSession, page: int, page_size: int) -> dict:
    query = select(ContentScore).order_by(desc(ContentScore.total_score))
    items, total, page, pages = await paginate(query, page, page_size, db)
    results = []
    for item in items:
        d = {"content_id": item.content_id, "content_type": item.content_type, "total_score": item.total_score}
        for col in ("engagement_score", "watch_time_score", "relevance_score", "rider_boost_score", "trending_score", "viral_score", "is_viral"):
            d[col] = getattr(item, col, None)
        d["score"] = score_content(item)
        results.append(d)
    return {"items": results, "total": total, "page": page, "pages": pages}


async def get_latest(db: AsyncSession, page: int, page_size: int) -> dict:
    query = select(ContentScore).order_by(desc(ContentScore.last_calculated))
    items, total, page, pages = await paginate(query, page, page_size, db)
    return {"items": [{"content_id": i.content_id, "content_type": i.content_type, "total_score": i.total_score} for i in items], "total": total, "page": page, "pages": pages}


async def get_following(db: AsyncSession, user_id: str | None, page: int, page_size: int) -> dict:
    if not user_id:
        return {"items": [], "total": 0, "page": page, "pages": 0}
    from common_pkg.models.user import User
    query = select(ContentScore).order_by(desc(ContentScore.total_score))
    items, total, page, pages = await paginate(query, page, page_size, db)
    return {"items": [{"content_id": i.content_id, "content_type": i.content_type, "total_score": i.total_score} for i in items], "total": total, "page": page, "pages": pages}


async def get_viral(db: AsyncSession, page: int, page_size: int) -> dict:
    query = select(ContentScore).where(ContentScore.is_viral == True).order_by(desc(ContentScore.viral_score))
    items, total, page, pages = await paginate(query, page, page_size, db)
    return {"items": [{"content_id": i.content_id, "content_type": i.content_type, "viral_score": i.viral_score} for i in items], "total": total, "page": page, "pages": pages}


async def get_content_score(db: AsyncSession, content_id: str) -> dict:
    result = await db.execute(select(ContentScore).where(ContentScore.content_id == content_id))
    score = result.scalar_one_or_none()
    if not score:
        return {"error": "not found"}
    return {c.name: getattr(score, c.name) for c in ContentScore.__table__.columns}


async def record_engagement(
    db: AsyncSession,
    content_id: str,
    content_type: str,
    engagement_type: str,
    weight: float = 1.0,
    user_id: str | None = None,
) -> None:
    signal = EngagementSignal(
        user_id=user_id or "00000000-0000-0000-0000-000000000000",
        content_id=content_id,
        content_type=content_type,
        engagement_type=engagement_type,
        weight=weight,
        metadata_json={"recorded_at": now_utc().isoformat()},
    )
    db.add(signal)
    result = await db.execute(select(ContentScore).where(ContentScore.content_id == content_id))
    content_score = result.scalar_one_or_none()
    if content_score:
        multiplier = {"view": 1.0, "like": 2.0, "comment": 3.0, "share": 4.0, "watch": 2.5}.get(engagement_type, 1.0)
        content_score.engagement_score = safe_float(content_score.engagement_score) + (weight * multiplier * 0.1)
        content_score.last_calculated = now_utc()
        content_score.total_score = score_content(content_score)
    else:
        db.add(ContentScore(
            content_id=content_id,
            content_type=content_type,
            engagement_score=0.1,
            total_score=0.1,
            last_calculated=now_utc(),
        ))
