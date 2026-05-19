import json
import math
from datetime import datetime, timezone


class FeedBrain:
    def __init__(self):
        self._redis = None

    async def _get_redis(self):
        if self._redis is None:
            import redis.asyncio as aioredis
            from app.config import settings
            self._redis = aioredis.from_url(settings.REDIS_URL, decode_responses=True)
        return self._redis

    def calculate_score(self, engagement: float, watch_time: float, relevance: float, user_affinity: float, trend_boost: float, is_viral: bool = False) -> dict:
        score = (engagement * 0.35) + (watch_time * 0.25) + (relevance * 0.20) + (user_affinity * 0.10) + (trend_boost * 0.10)
        if is_viral:
            score = score * 3
        return {"raw_score": round(score, 4), "components": {
            "engagement_weighted": round(engagement * 0.35, 4),
            "watch_time_weighted": round(watch_time * 0.25, 4),
            "relevance_weighted": round(relevance * 0.20, 4),
            "user_affinity_weighted": round(user_affinity * 0.10, 4),
            "trend_boost_weighted": round(trend_boost * 0.10, 4),
        }, "viral_multiplier": 3 if is_viral else 1}

    async def rank_feed(self, db, user_id: str, items: list[dict], limit: int = 20) -> list[dict]:
        from app.services.identity_graph import IdentityGraphService
        identity = IdentityGraphService()
        user_emb = await identity.get_user_embedding(db, user_id)
        scored = []
        for item in items:
            engagement = item.get("engagement_rate", 0.5)
            watch_time = item.get("avg_watch_time_pct", 50) / 100.0
            relevance = item.get("relevance_score", 0.5)
            trend_boost = item.get("trending_score", 0)
            is_viral = item.get("is_viral", False)
            affinity = 0.5
            if user_emb:
                affinity = self._compute_affinity(user_emb, item.get("title", ""), item.get("content_type", ""))
            result = self.calculate_score(engagement, watch_time, relevance, affinity, trend_boost, is_viral)
            scored.append({**item, **result})
        scored.sort(key=lambda x: x["raw_score"], reverse=True)
        return scored[:limit]

    def _compute_affinity(self, user_emb: list[float], title: str, content_type: str) -> float:
        from app.services.ai_core import AIService
        ai = AIService()
        text = f"{title} {content_type}"
        content_emb = ai.get_embedding(text)
        return ai.compute_similarity(user_emb, content_emb)

    async def get_trending_boost(self, db, hours: int = 24) -> dict[str, float]:
        from sqlalchemy import text as sa_text
        rows = await db.execute(
            sa_text("""
                SELECT content_id, 
                    COUNT(*) FILTER (WHERE action = 'view') as views,
                    COUNT(*) FILTER (WHERE action = 'like') as likes,
                    COUNT(*) FILTER (WHERE action = 'share') as shares,
                    COUNT(*) FILTER (WHERE action = 'comment') as comments
                FROM interaction_events
                WHERE created_at > NOW() - INTERVAL ':hours hours'
                GROUP BY content_id
            """),
            {"hours": hours},
        )
        boosts = {}
        for row in rows.fetchall():
            total_interactions = row.likes + row.shares * 3 + row.comments * 2
            view_velocity = row.views / max(hours, 1)
            boost = math.log10(max(total_interactions, 1)) * (view_velocity / 100)
            boosts[row.content_id] = min(1.0, boost)
        return boosts
