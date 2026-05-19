import json

import numpy as np

from app.services.ai_core import AIService
from app.services.identity_graph import IdentityGraphService


class RecommendationService:
    def __init__(self):
        self.ai = AIService()
        self.identity = IdentityGraphService()
        self._redis = None

    async def _get_redis(self):
        if self._redis is None:
            import redis.asyncio as aioredis
            from app.config import settings
            self._redis = aioredis.from_url(settings.REDIS_URL, decode_responses=True)
        return self._redis

    async def _cached_or_compute(self, cache_key: str, compute_fn, ttl: int = 300):
        try:
            r = await self._get_redis()
            cached = await r.get(cache_key)
            if cached:
                return json.loads(cached)
        except Exception:
            pass
        result = await compute_fn()
        try:
            r = await self._get_redis()
            await r.setex(cache_key, ttl, json.dumps(result, default=str))
        except Exception:
            pass
        return result

    async def get_feed_recommendations(self, db, user_id: str, limit: int = 20) -> list:
        async def compute():
            user_emb = await self.identity.get_user_embedding(db, user_id)
            if not user_emb:
                return []
            user_vec = np.array(user_emb, dtype=np.float32)
            from sqlalchemy import text as sa_text
            rows = await db.execute(sa_text("SELECT id, title, content_type FROM content ORDER BY created_at DESC LIMIT 200"))
            results = []
            for row in rows.fetchall():
                content_id, title, ctype = row
                text_for_emb = f"{title or ''} {ctype or ''}"
                content_emb = np.array(self.ai.get_embedding(text_for_emb), dtype=np.float32)
                sim = float(np.dot(user_vec, content_emb))
                results.append({"content_id": content_id, "title": title, "content_type": ctype, "score": round(sim, 4)})
            results.sort(key=lambda x: x["score"], reverse=True)
            return results[:limit]

        return await self._cached_or_compute(f"feed:{user_id}:{limit}", compute)

    async def get_rider_recommendations(self, db, user_id: str, filters: dict | None = None, limit: int = 20) -> list:
        async def compute():
            user_emb = await self.identity.get_user_embedding(db, user_id)
            if not user_emb:
                return []
            user_vec = np.array(user_emb, dtype=np.float32)
            from sqlalchemy import text as sa_text
            query = "SELECT id, display_name, bio FROM rider_profiles LIMIT 200"
            if filters:
                conditions = []
                if filters.get("sport"):
                    conditions.append(f"sport = '{filters['sport']}'")
                if conditions:
                    query = "SELECT id, display_name, bio FROM rider_profiles WHERE " + " AND ".join(conditions) + " LIMIT 200"
            rows = await db.execute(sa_text(query))
            results = []
            for row in rows.fetchall():
                rid, name, bio = row
                text_for_emb = f"{name or ''} {bio or ''}"
                rider_emb = np.array(self.ai.get_embedding(text_for_emb), dtype=np.float32)
                sim = float(np.dot(user_vec, rider_emb))
                results.append({"rider_id": rid, "display_name": name, "score": round(sim, 4)})
            results.sort(key=lambda x: x["score"], reverse=True)
            return results[:limit]

        return await self._cached_or_compute(f"riders:{user_id}:{limit}:{json.dumps(filters or {})}", compute)

    async def get_talent_recommendations(self, db, company_id: str, filters: dict | None = None, limit: int = 20) -> list:
        async def compute():
            from sqlalchemy import text as sa_text
            result = await db.execute(sa_text("SELECT focus_areas, budget FROM company_profiles WHERE id = :id"), {"id": company_id})
            company = result.fetchone()
            company_focus = company.focus_areas if company else []
            company_budget = company.budget if company else 50000
            query = "SELECT id, display_name, bio, category, followers FROM rider_profiles LIMIT 200"
            if filters:
                conditions = []
                if filters.get("sport"):
                    conditions.append(f"sport = '{filters['sport']}'")
                if filters.get("discipline"):
                    conditions.append(f"discipline = '{filters['discipline']}'")
                if conditions:
                    query = "SELECT id, display_name, bio, category, followers FROM rider_profiles WHERE " + " AND ".join(conditions) + " LIMIT 200"
            rows = await db.execute(sa_text(query))
            results = []
            for row in rows.fetchall():
                rid, name, bio, category, followers = row
                rider_text = f"{name or ''} {bio or ''} {category or ''}"
                rider_emb = np.array(self.ai.get_embedding(rider_text), dtype=np.float32)
                focus_text = " ".join(company_focus) if company_focus else ""
                company_emb = np.array(self.ai.get_embedding(focus_text), dtype=np.float32)
                sim = float(np.dot(rider_emb, company_emb))
                results.append({
                    "rider_id": rid, "display_name": name, "category": category,
                    "followers": followers, "score": round(sim, 4),
                })
            results.sort(key=lambda x: (x["score"], x["followers"] or 0), reverse=True)
            return results[:limit]

        return await self._cached_or_compute(f"talent:{company_id}:{limit}", compute)

    async def get_sponsorship_matches(self, db, rider_id: str, limit: int = 20) -> list:
        async def compute():
            from sqlalchemy import text as sa_text
            rider_row = await db.execute(sa_text("SELECT id, display_name, bio, category, followers FROM rider_profiles WHERE id = :id"), {"id": rider_id})
            rider = rider_row.fetchone()
            if not rider:
                return []
            rider_text = f"{rider.display_name or ''} {rider.bio or ''} {rider.category or ''}"
            rider_emb = np.array(self.ai.get_embedding(rider_text), dtype=np.float32)
            companies = await db.execute(sa_text("SELECT id, name, focus_areas, budget FROM company_profiles LIMIT 100"))
            results = []
            for row in companies.fetchall():
                cid, name, focus_areas, budget = row
                focus_text = " ".join(focus_areas) if focus_areas else ""
                company_emb = np.array(self.ai.get_embedding(focus_text), dtype=np.float32)
                sim = float(np.dot(rider_emb, company_emb))
                results.append({
                    "company_id": cid, "company_name": name,
                    "budget": budget, "score": round(sim, 4),
                })
            results.sort(key=lambda x: x["score"], reverse=True)
            return results[:limit]

        return await self._cached_or_compute(f"sponsorship:{rider_id}:{limit}", compute)

    async def get_similar_content(self, db, content_id: str, content_type: str, limit: int = 20) -> list:
        async def compute():
            from sqlalchemy import text as sa_text
            row = await db.execute(
                sa_text("SELECT id, title FROM content WHERE id = :id AND content_type = :ctype"),
                {"id": content_id, "ctype": content_type},
            )
            content = row.fetchone()
            if not content:
                return []
            content_emb = np.array(self.ai.get_embedding(content.title or ""), dtype=np.float32)
            rows = await db.execute(
                sa_text("SELECT id, title, content_type FROM content WHERE id != :id AND content_type = :ctype LIMIT 200"),
                {"id": content_id, "ctype": content_type},
            )
            results = []
            for row in rows.fetchall():
                cid, title, ctype = row
                other_emb = np.array(self.ai.get_embedding(title or ""), dtype=np.float32)
                sim = float(np.dot(content_emb, other_emb))
                results.append({"content_id": cid, "title": title, "content_type": ctype, "score": round(sim, 4)})
            results.sort(key=lambda x: x["score"], reverse=True)
            return results[:limit]

        return await self._cached_or_compute(f"similar:{content_id}:{limit}", compute)
