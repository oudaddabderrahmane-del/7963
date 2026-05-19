import json
from datetime import datetime, timezone

import numpy as np

from app.services.ai_core import AIService


class IdentityGraphService:
    def __init__(self):
        self.ai = AIService()
        self._redis = None

    async def _get_redis(self):
        if self._redis is None:
            import redis.asyncio as aioredis
            from app.config import settings
            self._redis = aioredis.from_url(settings.REDIS_URL, decode_responses=True)
        return self._redis

    async def _cache_profile(self, user_id: str, profile: dict):
        try:
            r = await self._get_redis()
            await r.setex(f"profile:{user_id}", 300, json.dumps(profile, default=str))
        except Exception:
            pass

    async def _get_cached_profile(self, user_id: str) -> dict | None:
        try:
            r = await self._get_redis()
            data = await r.get(f"profile:{user_id}")
            if data:
                return json.loads(data)
        except Exception:
            pass
        return None

    async def track_event(self, db, user_id: str, event_type: str, event_data: dict) -> None:
        from app.models.ai_models import UserBehaviorEvent
        event = UserBehaviorEvent(
            user_id=user_id,
            event_type=event_type,
            event_data=event_data,
            source=event_data.get("source", "api"),
            session_id=event_data.get("session_id"),
        )
        db.add(event)

    async def build_user_profile(self, db, user_id: str) -> dict:
        cached = await self._get_cached_profile(user_id)
        if cached:
            return cached

        from sqlalchemy import text as sa_text
        rows = await db.execute(
            sa_text("SELECT event_type, event_data FROM user_behavior_events WHERE user_id = :uid ORDER BY created_at DESC LIMIT 100"),
            {"uid": user_id},
        )
        events = rows.fetchall()

        content_types = {}
        categories = {}
        total = len(events)

        for row in events:
            event_type, event_data = row
            ed = event_data or {}
            ct = ed.get("content_type")
            if ct:
                content_types[ct] = content_types.get(ct, 0) + 1
            cat = ed.get("category")
            if cat:
                categories[cat] = categories.get(cat, 0) + 1

        profile = {
            "user_id": user_id,
            "total_events": total,
            "preferred_content_types": [k for k, v in sorted(content_types.items(), key=lambda x: -x[1])],
            "preferred_categories": [k for k, v in sorted(categories.items(), key=lambda x: -x[1])],
            "interest_vector": None,
            "skill_level": "beginner",
            "last_updated": datetime.now(timezone.utc).isoformat(),
        }

        interest_text = " ".join(profile["preferred_content_types"] + profile["preferred_categories"])
        if interest_text.strip():
            profile["interest_vector"] = self.ai.get_embedding(interest_text)

        await self._cache_profile(user_id, profile)
        return profile

    async def get_user_embedding(self, db, user_id: str) -> list[float]:
        profile = await self.build_user_profile(db, user_id)
        if profile.get("interest_vector"):
            return profile["interest_vector"]
        return self.ai.get_embedding(user_id)

    async def get_user_skills(self, db, user_id: str) -> dict:
        from sqlalchemy import text as sa_text
        rows = await db.execute(
            sa_text("""
                SELECT event_type, event_data FROM user_behavior_events
                WHERE user_id = :uid AND event_type IN ('ride_complete', 'score_achieved', 'challenge_completed')
                ORDER BY created_at DESC LIMIT 50
            """),
            {"uid": user_id},
        )
        events = rows.fetchall()
        scores = []
        for row in events:
            event_type, event_data = row
            ed = event_data or {}
            score = ed.get("score") or ed.get("performance")
            if score is not None:
                scores.append(float(score))

        if not scores:
            return {"skill_level": "beginner", "avg_score": 0, "total_rides": 0}

        avg = sum(scores) / len(scores)
        if avg >= 90:
            level = "elite"
        elif avg >= 75:
            level = "professional"
        elif avg >= 50:
            level = "intermediate"
        else:
            level = "beginner"

        return {"skill_level": level, "avg_score": round(avg, 1), "total_rides": len(scores)}

    async def get_similar_users(self, db, user_id: str, limit: int = 20) -> list:
        user_emb = np.array(await self.get_user_embedding(db, user_id), dtype=np.float32)
        from sqlalchemy import text as sa_text
        rows = await db.execute(
            sa_text("SELECT DISTINCT user_id FROM user_behavior_events WHERE user_id != :uid LIMIT 100"),
            {"uid": user_id},
        )
        results = []
        for row in rows.fetchall():
            other_id = row[0]
            other_emb = np.array(await self.get_user_embedding(db, other_id), dtype=np.float32)
            sim = float(np.dot(user_emb, other_emb))
            results.append({"user_id": other_id, "similarity": round(sim, 4)})
        results.sort(key=lambda x: x["similarity"], reverse=True)
        return results[:limit]
