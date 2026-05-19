import logging
from typing import Any, Optional
from uuid import UUID

from app.config import settings
from app.core.redis_manager import redis_manager
from app.services.ai_service import ai_service

logger = logging.getLogger("7963.recommendation_service")


class RecommendationService:
    async def get_feed_recommendations(self, user_id: str | UUID, top_k: int = 20) -> list[dict]:
        cache_key = f"feed:rec:{user_id}"
        cached = await redis_manager.get("recommendations", cache_key)
        if cached:
            return cached[:top_k]
        return []

    async def get_rider_recommendations(self, user_id: str | UUID, top_k: int = 10) -> list[dict]:
        cache_key = f"riders:rec:{user_id}"
        cached = await redis_manager.get("recommendations", cache_key)
        if cached:
            return cached[:top_k]
        return []

    async def get_talent_recommendations(self, company_id: str | UUID, criteria: dict[str, Any] | None = None, top_k: int = 20) -> list[dict]:
        from app.models.rider import RiderProfile, RiderStat
        from app.core.database import db
        from sqlalchemy import select, desc

        query = select(RiderProfile).where(RiderProfile.is_available == True).order_by(desc(RiderProfile.rider_score)).limit(top_k * 2)
        rows = await db.fetch_all(query)

        results = []
        for row in rows:
            rider_dict = {
                "id": str(row.id),
                "user_id": str(row.user_id),
                "category": row.category,
                "rider_score": row.rider_score or 0,
                "consistency_score": row.consistency_score or 0,
                "speed_score": row.speed_score or 0,
                "smoothness_score": row.smoothness_score or 0,
                "precision_score": row.precision_score or 0,
                "total_races": row.total_races or 0,
                "wins": row.wins or 0,
                "podiums": row.podiums or 0,
                "nationality": row.nationality,
                "team": row.team,
            }

            if criteria:
                match_score = self._compute_match_score(rider_dict, criteria)
                if match_score > 0:
                    rider_dict["match_score"] = match_score
                    results.append(rider_dict)
            else:
                results.append(rider_dict)

        results.sort(key=lambda x: x.get("match_score", x.get("rider_score", 0)), reverse=True)
        return results[:top_k]

    async def get_sponsorship_matches(self, rider_id: str | UUID, top_k: int = 10) -> list[dict]:
        from app.models.company import CompanyProfile
        from app.core.database import db
        from sqlalchemy import select

        query = select(CompanyProfile).where(CompanyProfile.active_sponsorships > 0).limit(top_k)
        rows = await db.fetch_all(query)
        return [
            {
                "id": str(row.id),
                "user_id": str(row.user_id),
                "company_name": row.company_name,
                "industry": row.industry,
                "active_sponsorships": row.active_sponsorships,
            }
            for row in rows
        ]

    def _compute_match_score(self, rider: dict, criteria: dict) -> float:
        score = 0.0
        if "category" in criteria and rider.get("category") == criteria["category"]:
            score += 30
        if "nationality" in criteria and rider.get("nationality") == criteria["nationality"]:
            score += 20
        if "min_score" in criteria:
            rider_score = rider.get("rider_score", 0)
            if rider_score >= criteria["min_score"]:
                score += min(rider_score * 0.5, 50)
        if "min_races" in criteria and rider.get("total_races", 0) >= criteria["min_races"]:
            score += 10
        return min(score, 100)


recommendation_service = RecommendationService()
