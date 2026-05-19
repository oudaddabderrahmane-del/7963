import json
from app.services.ai_core import AIService


class SearchBrain:
    def __init__(self):
        self.ai = AIService()
        self._redis = None

    async def _get_redis(self):
        if self._redis is None:
            import redis.asyncio as aioredis
            from app.config import settings
            self._redis = aioredis.from_url(settings.REDIS_URL, decode_responses=True)
        return self._redis

    async def semantic_search(self, db, query: str, content_type: str | None = None, limit: int = 20) -> list[dict]:
        query_emb = self.ai.get_embedding(query)
        from app.services.vector_store import vector_store
        results = vector_store.search(query_emb, top_k=limit * 3)
        if not results:
            return await self._keyword_fallback(db, query, content_type, limit)
        content_ids = [r["item_id"] for r in results]
        if content_type:
            from sqlalchemy import text as sa_text
            rows = await db.execute(
                sa_text("SELECT id, title, description, content_type FROM content WHERE id = ANY(:ids) AND content_type = :ctype LIMIT :lim"),
                {"ids": content_ids, "ctype": content_type, "lim": limit},
            )
        else:
            from sqlalchemy import text as sa_text
            rows = await db.execute(
                sa_text("SELECT id, title, description, content_type FROM content WHERE id = ANY(:ids) LIMIT :lim"),
                {"ids": content_ids, "lim": limit},
            )
        scored = []
        for row in rows.fetchall():
            for r in results:
                if r["item_id"] == row.id:
                    scored.append({
                        "id": row.id, "title": row.title, "description": row.description,
                        "content_type": row.content_type, "score": r["score"],
                    })
                    break
        scored.sort(key=lambda x: x["score"], reverse=True)
        return scored[:limit]

    async def search_users(self, db, query: str, role: str | None = None, limit: int = 20) -> list[dict]:
        from sqlalchemy import text as sa_text
        search_pattern = f"%{query}%"
        if role:
            rows = await db.execute(
                sa_text("SELECT id, display_name, username, bio, role, avatar_url FROM rider_profiles WHERE display_name ILIKE :q OR username ILIKE :q OR bio ILIKE :q AND role = :role LIMIT :lim"),
                {"q": search_pattern, "role": role, "lim": limit},
            )
        else:
            rows = await db.execute(
                sa_text("SELECT id, display_name, username, bio, role, avatar_url FROM rider_profiles WHERE display_name ILIKE :q OR username ILIKE :q OR bio ILIKE :q LIMIT :lim"),
                {"q": search_pattern, "lim": limit},
            )
        return [dict(r._mapping) for r in rows.fetchall()]

    async def autocomplete(self, db, prefix: str, limit: int = 10) -> list[str]:
        from sqlalchemy import text as sa_text
        try:
            cached = await self._cached(f"autocomplete:{prefix}")
            if cached:
                return cached
        except:
            pass
        pattern = f"{prefix}%"
        rows = await db.execute(
            sa_text("SELECT DISTINCT title FROM content WHERE title ILIKE :p LIMIT :lim"),
            {"p": pattern, "lim": limit},
        )
        results = [r[0] for r in rows.fetchall() if r[0]]
        try:
            r = await self._get_redis()
            await r.setex(f"autocomplete:{prefix}", 60, json.dumps(results))
        except:
            pass
        return results

    async def _cached(self, key: str):
        r = await self._get_redis()
        data = await r.get(key)
        if data:
            return json.loads(data)
        return None

    async def _keyword_fallback(self, db, query: str, content_type: str | None = None, limit: int = 20) -> list[dict]:
        from sqlalchemy import text as sa_text
        pattern = f"%{query}%"
        if content_type:
            rows = await db.execute(
                sa_text("SELECT id, title, description, content_type FROM content WHERE (title ILIKE :q OR description ILIKE :q) AND content_type = :ctype LIMIT :lim"),
                {"q": pattern, "ctype": content_type, "lim": limit},
            )
        else:
            rows = await db.execute(
                sa_text("SELECT id, title, description, content_type FROM content WHERE title ILIKE :q OR description ILIKE :q LIMIT :lim"),
                {"q": pattern, "lim": limit},
            )
        return [dict(r._mapping) for r in rows.fetchall()]
