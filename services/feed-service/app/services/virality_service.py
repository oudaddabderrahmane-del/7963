from sqlalchemy import desc
from sqlalchemy.ext.asyncio import AsyncSession
from common_pkg.utils.helpers import safe_float, paginate
from app.models.feed import ContentScore

VIRALITY_THRESHOLDS = {
    "min_engagement_spike": 50,
    "min_share_rate": 0.30,
    "min_watch_time": 0.70,
    "min_comment_velocity": 10,
}

BOOST_MULTIPLIER = 3.0


async def detect_viral(content, recent_engagement: int) -> dict:
    signals = {}
    is_viral = True

    spike = _check_engagement_spike(recent_engagement, getattr(content, "engagement_score", 0) or 0)
    signals["engagement_spike"] = spike
    if not spike:
        is_viral = False

    share_rate = _check_share_rate(0, 0)
    signals["share_rate"] = share_rate
    if not share_rate:
        is_viral = False

    watch = _check_watch_time(0.0, 0.0)
    signals["watch_time"] = watch
    if not watch:
        is_viral = False

    comment_vel = _check_comment_velocity(0, 24)
    signals["comment_velocity"] = comment_vel
    if not comment_vel:
        is_viral = False

    viral_score = await calculate_viral_score(content, recent_engagement) if is_viral else 0.0

    return {
        "is_viral": is_viral,
        "score": viral_score,
        "signals": signals,
    }


async def calculate_viral_score(content, engagement: int) -> float:
    base = safe_float(getattr(content, "total_score", 0))
    return base * BOOST_MULTIPLIER + (engagement * 0.01)


async def get_viral_content(db: AsyncSession, page: int, page_size: int) -> dict:
    query = select(ContentScore).where(ContentScore.is_viral == True).order_by(desc(ContentScore.viral_score))
    items, total, page, pages = await paginate(query, page, page_size, db)
    return {
        "items": [
            {
                "content_id": i.content_id,
                "content_type": i.content_type,
                "viral_score": i.viral_score,
                "total_score": i.total_score,
                "is_viral": i.is_viral,
            }
            for i in items
        ],
        "total": total,
        "page": page,
        "pages": pages,
    }


def _check_engagement_spike(current: float, previous: float) -> bool:
    if previous <= 0:
        return current >= VIRALITY_THRESHOLDS["min_engagement_spike"]
    return (current / previous) >= 2.0 and current >= VIRALITY_THRESHOLDS["min_engagement_spike"]


def _check_share_rate(shares: int, views: int) -> bool:
    if views <= 0:
        return False
    return (shares / views) >= VIRALITY_THRESHOLDS["min_share_rate"]


def _check_watch_time(avg_watch: float, content_duration: float) -> bool:
    if content_duration <= 0:
        return False
    return (avg_watch / content_duration) >= VIRALITY_THRESHOLDS["min_watch_time"]


def _check_comment_velocity(recent_comments: int, hours: int) -> bool:
    if hours <= 0:
        return False
    velocity = recent_comments / hours
    return velocity >= VIRALITY_THRESHOLDS["min_comment_velocity"]
