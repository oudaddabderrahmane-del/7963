import logging
from typing import Any, Optional
from uuid import UUID

from app.config import settings
from app.core.database import db
from app.core.redis_manager import redis_manager
from app.core.vector_store import vector_store, embedding_service
from app.models.rider import RiderProfile
from app.models.company import CompanyProfile
from app.models.media import ContentScore
from app.models.identity import IdentityGraph
from app.services.identity_graph import identity_graph_service
from app.services.ai_service import ai_service
from sqlalchemy import select, desc

logger = logging.getLogger("7963.recommendation")


class GlobalRecommendationEngine:
    async def get_personalized_recommendations(self, user_id: str | UUID,
                                                 top_k: int = 20) -> dict[str, Any]:
        cache_key = f"rec:global:{user_id}:{top_k}"
        cached = await redis_manager.get("recommendations", cache_key)
        if cached:
            return cached

        context = await identity_graph_service.get_recommendation_context(str(user_id))
        interest_categories = context.get("interest_categories", [])
        skill_level = context.get("skill_level", "beginner")

        recommendations = {
            "riders": await self._recommend_riders(user_id, interest_categories, top_k=5),
            "content": await self._recommend_content(user_id, top_k=10),
            "companies": await self._recommend_companies(interest_categories, top_k=5),
            "context": context,
        }

        await redis_manager.set("recommendations", cache_key, recommendations, ttl=300)
        return recommendations

    async def _recommend_riders(self, user_id: str | UUID,
                                 interests: list[str], top_k: int = 5) -> list[dict]:
        query = select(RiderProfile).order_by(desc(RiderProfile.rider_score)).limit(top_k * 3)
        rows = await db.fetch_all(query)

        results = []
        for row in rows:
            if str(row.user_id) == str(user_id):
                continue
            score = row.rider_score or 0
            if interests and row.category in interests:
                score *= 1.2
            results.append({
                "id": str(row.id),
                "user_id": str(row.user_id),
                "category": row.category,
                "rider_score": score,
                "nationality": row.nationality,
                "team": row.team,
            })
            if len(results) >= top_k:
                break

        return results

    async def _recommend_content(self, user_id: str | UUID, top_k: int = 10) -> list[dict]:
        try:
            user_embedding = None
            graph = await db.fetch_one(
                select(IdentityGraph).where(IdentityGraph.user_id == str(user_id))
            )
            if graph and graph.embedding_vector and any(v != 0 for v in graph.embedding_vector[:5]):
                user_embedding = graph.embedding_vector
        except Exception:
            user_embedding = None

        if user_embedding:
            try:
                similar = await vector_store.search(user_embedding, top_k=top_k * 2)
                return [
                    {"id": s.get("id"), "score": s.get("score", 0), "metadata": s.get("metadata", {})}
                    for s in similar if s.get("score", 0) > 0.3
                ][:top_k]
            except Exception:
                pass

        scores = await db.fetch_all(
            select(ContentScore)
            .where(ContentScore.content_type == "post")
            .order_by(desc(ContentScore.feed_score))
            .limit(top_k)
        )
        return [
            {"content_id": s.content_id, "score": s.feed_score}
            for s in scores
        ]

    async def _recommend_companies(self, interests: list[str], top_k: int = 5) -> list[dict]:
        query = select(CompanyProfile).order_by(desc(CompanyProfile.is_verified)).limit(top_k)
        rows = await db.fetch_all(query)
        return [
            {
                "id": str(r.id),
                "company_name": r.company_name,
                "industry": r.industry,
                "is_verified": r.is_verified,
            }
            for r in rows
        ]

    async def search_semantic(self, query_text: str, top_k: int = 20) -> list[dict]:
        return await ai_service.search_similar(query_text, top_k)

    async def get_recommendation_stats(self) -> dict[str, Any]:
        return {
            "status": "active",
            "embedding_dim": settings.vector_dimension,
            "index_type": settings.vector_index_type,
            "top_k_default": settings.recommendation_top_k,
            "cache_enabled": True,
        }


global_recommender = GlobalRecommendationEngine()
