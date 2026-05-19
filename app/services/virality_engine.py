import logging
import time
from typing import Any, Optional
from collections import defaultdict

from app.core.database import db
from app.core.redis_manager import redis_manager
from app.models.media import ContentScore, EngagementSignal
from sqlalchemy import select, func, desc

logger = logging.getLogger("7963.virality_engine")


class ViralityDetector:
    VIRALITY_THRESHOLDS = {
        "engagement_spike_min": 50,
        "share_rate_min": 0.3,
        "watch_time_pct_min": 0.7,
        "comment_velocity_min": 10,
    }

    VIRALITY_BOOST_MULTIPLIER = 3.0

    async def analyze_content(self, content_id: str, content_type: str) -> dict[str, Any]:
        now = time.time()
        one_hour_ago = now - 3600
        two_hours_ago = now - 7200

        recent_signals = await db.fetch_all(
            select(EngagementSignal).where(
                EngagementSignal.content_id == content_id,
                EngagementSignal.content_type == content_type,
            )
        )

        if not recent_signals:
            return {"is_viral": False, "virality_score": 0.0}

        signals_by_type = defaultdict(list)
        for s in recent_signals:
            signals_by_type[s.signal_type].append(s)

        recent = [s for s in recent_signals if s.created_at and s.created_at.timestamp() >= one_hour_ago]
        previous = [s for s in recent_signals if s.created_at and two_hours_ago <= s.created_at.timestamp() < one_hour_ago]

        recent_engagement = len(recent)
        previous_engagement = len(previous)
        engagement_spike = recent_engagement - previous_engagement if previous_engagement > 0 else recent_engagement

        total_shares = len([s for s in recent if s.signal_type == "share"])
        total_views = len([s for s in recent if s.signal_type in ("view", "watch")])
        share_rate = total_shares / max(total_views, 1)

        watch_signals = [s for s in recent if s.signal_type == "watch_time" and s.signal_value]
        avg_watch_pct = sum(s.signal_value for s in watch_signals) / max(len(watch_signals), 1) if watch_signals else 0

        comment_signals = [s for s in recent if s.signal_type == "comment"]
        comment_velocity = len(comment_signals)

        signals = {
            "engagement_spike": engagement_spike,
            "share_rate": share_rate,
            "avg_watch_pct": avg_watch_pct,
            "comment_velocity": comment_velocity,
        }

        conditions_met = 0
        if engagement_spike >= self.VIRALITY_THRESHOLDS["engagement_spike_min"]:
            conditions_met += 1
        if share_rate >= self.VIRALITY_THRESHOLDS["share_rate_min"]:
            conditions_met += 1
        if avg_watch_pct >= self.VIRALITY_THRESHOLDS["watch_time_pct_min"]:
            conditions_met += 1
        if comment_velocity >= self.VIRALITY_THRESHOLDS["comment_velocity_min"]:
            conditions_met += 1

        virality_score = (
            min(engagement_spike / 100, 1.0) * 0.30
            + min(share_rate, 1.0) * 0.25
            + min(avg_watch_pct, 1.0) * 0.25
            + min(comment_velocity / 50, 1.0) * 0.20
        ) * 100

        is_viral = conditions_met >= 3 and virality_score >= 50

        if is_viral:
            logger.info(f"VIRAL DETECTED: {content_type}:{content_id} — score={virality_score:.1f}, conditions={conditions_met}/4")
            await self._apply_viral_boost(content_id, content_type, virality_score)

        await self._update_content_viral_status(content_id, content_type, is_viral, virality_score)

        return {
            "is_viral": is_viral,
            "virality_score": round(virality_score, 2),
            "conditions_met": conditions_met,
            "signals": signals,
            "boost_applied": is_viral,
        }

    async def _apply_viral_boost(self, content_id: str, content_type: str, virality_score: float):
        cache_key = f"viral:boost:{content_type}:{content_id}"
        await redis_manager.set("virality", cache_key, {
            "content_id": content_id,
            "content_type": content_type,
            "virality_score": virality_score,
            "boost_multiplier": self.VIRALITY_BOOST_MULTIPLIER,
            "detected_at": time.time(),
        }, ttl=86400)

        trending_key = "trending:viral"
        trending = await redis_manager.get("virality", trending_key) or []
        trending.insert(0, {
            "content_id": content_id,
            "content_type": content_type,
            "virality_score": virality_score,
            "boost": self.VIRALITY_BOOST_MULTIPLIER,
        })
        await redis_manager.set("virality", trending_key, trending[:100], ttl=3600)

        await redis_manager.delete_pattern("feed", "feed:*")

    async def _update_content_viral_status(self, content_id: str, content_type: str,
                                            is_viral: bool, virality_score: float):
        existing = await db.fetch_one(
            select(ContentScore).where(
                ContentScore.content_id == content_id,
                ContentScore.content_type == content_type,
            )
        )
        async with db.get_session() as session:
            if existing:
                score_obj = await session.get(ContentScore, existing.id)
                if score_obj:
                    score_obj.is_viral = is_viral
                    score_obj.virality_score = virality_score
                    if is_viral:
                        score_obj.feed_score = (score_obj.feed_score or 0) * self.VIRALITY_BOOST_MULTIPLIER
            await session.commit()

    async def get_viral_trending(self, limit: int = 50) -> list[dict]:
        trending = await redis_manager.get("virality", "trending:viral") or []
        return trending[:limit]

    async def scan_for_viral_content(self):
        recent_scores = await db.fetch_all(
            select(ContentScore)
            .where(ContentScore.is_viral == False)
            .order_by(desc(ContentScore.score_updated_at))
            .limit(200)
        )
        results = []
        for score in recent_scores:
            result = await self.analyze_content(score.content_id, score.content_type)
            if result["is_viral"]:
                results.append(result)
        return results


virality_detector = ViralityDetector()
