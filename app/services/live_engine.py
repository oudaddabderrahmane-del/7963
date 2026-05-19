import logging
import time
from typing import Any, Optional
from uuid import UUID

from app.core.database import db
from app.core.redis_manager import redis_manager
from app.models.livestream import LiveStream
from app.models.media import EngagementSignal
from app.models.user import User
from app.models.rider import RiderProfile
from sqlalchemy import select, desc, func

logger = logging.getLogger("7963.live_engine")


class LiveEngine:
    async def get_viewer_analytics(self, stream_id: str) -> dict[str, Any]:
        stream = await db.fetch_one(select(LiveStream).where(LiveStream.id == stream_id))
        if not stream:
            return {"error": "Stream not found"}

        engagement_signals = await db.fetch_all(
            select(EngagementSignal).where(
                EngagementSignal.content_id == stream_id,
                EngagementSignal.content_type == "live",
            )
        )

        total_views = len([s for s in engagement_signals if s.signal_type == "view"])
        total_likes = len([s for s in engagement_signals if s.signal_type == "like"])
        total_comments = len([s for s in engagement_signals if s.signal_type == "comment"])
        total_shares = len([s for s in engagement_signals if s.signal_type == "share"])

        now_ts = time.time()
        recent = [s for s in engagement_signals if s.created_at and (now_ts - s.created_at.timestamp()) < 300]
        active_viewers = len(set(s.user_id for s in recent))

        return {
            "stream_id": stream_id,
            "title": stream.title or "",
            "is_live": stream.is_live,
            "total_views": stream.viewer_count or total_views,
            "peak_viewers": stream.peak_viewers or max(stream.viewer_count or 0, active_viewers),
            "active_viewers": active_viewers,
            "duration_minutes": stream.duration_minutes or 0,
            "engagement": {
                "total_likes": total_likes,
                "total_comments": total_comments,
                "total_shares": total_shares,
                "engagement_rate": round((total_likes + total_comments + total_shares) / max(active_viewers, 1), 2),
            },
        }

    async def get_engagement_heatmap(self, stream_id: str) -> list[dict]:
        signals = await db.fetch_all(
            select(EngagementSignal).where(
                EngagementSignal.content_id == stream_id,
                EngagementSignal.content_type == "live",
            ).order_by(EngagementSignal.created_at)
        )

        if not signals:
            return []

        minute_buckets: dict[int, int] = {}
        for s in signals:
            if s.created_at:
                minute_key = int(s.created_at.timestamp() / 60)
                minute_buckets[minute_key] = minute_buckets.get(minute_key, 0) + 1

        if not minute_buckets:
            return []

        base = min(minute_buckets.keys())
        max_val = max(minute_buckets.values()) or 1

        return [
            {
                "minute": minute - base,
                "activity_count": count,
                "intensity": round(count / max_val, 2),
            }
            for minute, count in sorted(minute_buckets.items())
        ]

    async def moderate_chat_message(self, text: str) -> dict[str, Any]:
        blocked_patterns = [
            "spam", "scam", "buy followers", "cheap", "free hack",
        ]
        is_blocked = any(pattern in text.lower() for pattern in blocked_patterns)
        return {
            "is_blocked": is_blocked,
            "reason": "Contains suspected spam content" if is_blocked else None,
            "sentiment": "neutral",
        }

    async def apply_live_ranking_boost(self, stream_id: str):
        stream = await db.fetch_one(select(LiveStream).where(LiveStream.id == stream_id))
        if not stream or not stream.is_live:
            return

        viewer_count = stream.viewer_count or 0
        duration_mins = stream.duration_minutes or 0

        if viewer_count > 50 and duration_mins > 10:
            boost_factor = min(viewer_count / 100, 10.0)
            cache_key = f"live:boost:{stream_id}"
            await redis_manager.set("live", cache_key, {
                "stream_id": stream_id,
                "boost_factor": boost_factor,
                "viewer_count": viewer_count,
            }, ttl=300)

            await redis_manager.set("live", "trending:live", [
                {"stream_id": stream_id, "boost": boost_factor, "viewers": viewer_count},
            ], ttl=60)

    async def get_live_ranking_boost(self, stream_id: str) -> float:
        cache_key = f"live:boost:{stream_id}"
        boost = await redis_manager.get("live", cache_key)
        return boost.get("boost_factor", 1.0) if boost else 1.0

    async def get_telemetry_overlay(self, stream_id: str, rider_id: str) -> dict[str, Any]:
        from app.models.telemetry import Telemetry
        rider = await db.fetch_one(select(RiderProfile).where(RiderProfile.user_id == rider_id))
        if not rider:
            return {}

        latest_telemetry = await db.fetch_all(
            select(Telemetry)
            .where(Telemetry.user_id == rider_id)
            .order_by(desc(Telemetry.created_at))
            .limit(100)
        )

        if not latest_telemetry:
            return {
                "speed": 0, "rpm": 0, "throttle": 0,
                "brake": 0, "gear": 0, "lateral_g": 0,
                "rider_score": rider.rider_score or 0,
            }

        latest = latest_telemetry[0]
        return {
            "speed": latest.speed or 0,
            "rpm": latest.rpm or 0,
            "throttle": latest.throttle or 0,
            "brake": latest.brake or 0,
            "gear": latest.gear or 0,
            "lateral_g": latest.lateral_g or 0,
            "rider_score": rider.rider_score or 0,
            "rider_name": rider.team or "",
        }


live_engine = LiveEngine()
