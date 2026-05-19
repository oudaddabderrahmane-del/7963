import logging
import time
from typing import Any, Optional
from uuid import UUID

from app.config import settings
from app.core.database import db
from app.core.redis_manager import redis_manager
from app.core.vector_store import vector_store, embedding_service
from app.models.user import User
from app.models.rider import RiderProfile
from app.models.company import CompanyProfile
from app.models.vehicle import Vehicle
from app.models.social import SocialPost
from app.models.recruitment import RecruitmentJob
from sqlalchemy import select, desc, or_, func

logger = logging.getLogger("7963.search_engine")


class GlobalSearchEngine:
    SEARCH_WEIGHTS = {
        "embedding_similarity": 0.5,
        "popularity": 0.2,
        "engagement": 0.2,
        "freshness": 0.1,
    }

    async def search_all(self, query: str, page: int = 1, page_size: int = 10) -> dict[str, Any]:
        cache_key = f"search:global:{query.lower().strip()}:{page}:{page_size}"
        cached = await redis_manager.get("search", cache_key)
        if cached:
            return cached

        if not query or len(query.strip()) < 2:
            return {"query": query, "error": "Query too short"}

        logger.info(f"Global search: '{query}' (page={page}, size={page_size})")
        tasks = {
            "riders": self.search_riders(query, page, page_size),
            "videos": self.search_videos(query, page, page_size),
            "companies": self.search_companies(query, page, page_size),
            "vehicles": self.search_vehicles(query, page, page_size),
            "posts": self.search_posts(query, page, page_size),
            "jobs": self.search_jobs(query, page, page_size),
        }

        import asyncio
        results = {}
        for key, coro in tasks.items():
            try:
                results[key] = await coro
            except Exception as e:
                logger.error(f"Search {key} failed: {e}")
                results[key] = {"data": [], "total": 0}

        response = {"query": query, "results": results}
        await redis_manager.set("search", cache_key, response, ttl=60)
        return response

    async def _compute_embedding_scores(self, query: str, texts: list[str],
                                         ids: list[str]) -> dict[str, float]:
        try:
            query_vec = await embedding_service.embed(query)
            scores = {}
            for tid, text in zip(ids, texts):
                text_vec = await embedding_service.embed(text[:512])
                import numpy as np
                a = np.array(query_vec)
                b = np.array(text_vec)
                norm = np.linalg.norm(a) * np.linalg.norm(b)
                sim = float(np.dot(a, b) / norm) if norm > 0 else 0
                scores[tid] = sim
            return scores
        except Exception:
            return {}

    async def _rank_results(self, items: list[dict], query: str,
                             id_field: str = "id",
                             popularity_field: str = None,
                             engagement_field: str = None,
                             freshness_field: str = "created_at") -> list[dict]:
        if not items:
            return items

        texts = [str(item.get("title", "") or item.get("name", "") or item.get("content", "") or "") for item in items]
        ids = [str(item.get(id_field, i)) for i, item in enumerate(items)]
        embedding_scores = await self._compute_embedding_scores(query, texts, ids)

        now_ts = time.time()

        for item in items:
            item_id = str(item.get(id_field, ""))
            embed_score = embedding_scores.get(item_id, 0.0)
            popularity = float(item.get(popularity_field, 0)) if popularity_field else 0
            engagement = float(item.get(engagement_field, 0)) if engagement_field else 0

            created = str(item.get(freshness_field, ""))
            freshness = 0.0
            if created and len(created) > 10:
                try:
                    from datetime import datetime
                    dt = datetime.fromisoformat(created.replace("Z", "+00:00"))
                    age_hours = (datetime.now(dt.tzinfo) - dt).total_seconds() / 3600
                    freshness = max(0, 100 - age_hours)
                except Exception:
                    freshness = 50.0
            else:
                freshness = 50.0

            max_score = 100.0
            item["_score"] = round(
                embed_score * self.SEARCH_WEIGHTS["embedding_similarity"] * max_score
                + min(popularity / max(popularity, 1), max_score) * self.SEARCH_WEIGHTS["popularity"]
                + min(engagement / max(engagement, 1), max_score) * self.SEARCH_WEIGHTS["engagement"]
                + min(freshness, max_score) * self.SEARCH_WEIGHTS["freshness"],
                2,
            )

        items.sort(key=lambda x: x.get("_score", 0), reverse=True)
        return items

    async def search_riders(self, query: str, page: int = 1, page_size: int = 10) -> dict:
        q = select(RiderProfile).where(
            or_(
                RiderProfile.category.ilike(f"%{query}%"),
                RiderProfile.team.ilike(f"%{query}%"),
                RiderProfile.nationality.ilike(f"%{query}%"),
                RiderProfile.bio.ilike(f"%{query}%"),
            )
        )
        total = await db.scalar(select(func.count()).select_from(q.subquery()))
        rows = await db.fetch_all(q.order_by(desc(RiderProfile.rider_score)).limit(page_size * 3))
        items = [
            {
                "id": str(r.id), "user_id": str(r.user_id),
                "title": f"{r.category} Rider",
                "name": r.team or r.category, "category": r.category,
                "nationality": r.nationality, "team": r.team,
                "popularity": r.rider_score or 0,
                "rider_score": r.rider_score,
                "total_races": r.total_races, "wins": r.wins,
                "is_available": r.is_available,
                "created_at": str(r.created_at) if r.created_at else "",
            }
            for r in rows
        ]
        items = await self._rank_results(items, query, popularity_field="rider_score")
        return {"data": items[:page_size], "total": total or 0}

    async def search_videos(self, query: str, page: int = 1, page_size: int = 10) -> dict:
        from app.models.video import Video
        q = select(Video).where(
            or_(
                Video.title.ilike(f"%{query}%"),
                Video.description.ilike(f"%{query}%"),
                Video.tags.any(query.lower()),
            )
        )
        total = await db.scalar(select(func.count()).select_from(q.subquery()))
        rows = await db.fetch_all(q.order_by(desc(Video.view_count)).limit(page_size * 3))
        items = [
            {
                "id": str(r.id), "user_id": str(r.user_id),
                "title": r.title, "description": r.description,
                "view_count": r.view_count or 0,
                "like_count": r.like_count or 0,
                "engagement": (r.view_count or 0) + (r.like_count or 0) * 3,
                "duration": r.duration_seconds,
                "created_at": str(r.created_at) if r.created_at else "",
            }
            for r in rows
        ]
        items = await self._rank_results(items, query, popularity_field="view_count", engagement_field="like_count")
        return {"data": items[:page_size], "total": total or 0}

    async def search_companies(self, query: str, page: int = 1, page_size: int = 10) -> dict:
        q = select(CompanyProfile).where(
            or_(
                CompanyProfile.company_name.ilike(f"%{query}%"),
                CompanyProfile.industry.ilike(f"%{query}%"),
                CompanyProfile.description.ilike(f"%{query}%"),
                CompanyProfile.headquarters.ilike(f"%{query}%"),
            )
        )
        total = await db.scalar(select(func.count()).select_from(q.subquery()))
        rows = await db.fetch_all(q.order_by(desc(CompanyProfile.is_verified)).limit(page_size * 3))
        items = [
            {
                "id": str(r.id), "user_id": str(r.user_id),
                "title": r.company_name, "industry": r.industry,
                "description": r.description, "headquarters": r.headquarters,
                "is_verified": r.is_verified,
                "popularity": r.follower_count or 0,
                "open_jobs_count": r.open_jobs_count,
                "created_at": str(r.created_at) if r.created_at else "",
            }
            for r in rows
        ]
        items = await self._rank_results(items, query, popularity_field="follower_count")
        return {"data": items[:page_size], "total": total or 0}

    async def search_vehicles(self, query: str, page: int = 1, page_size: int = 10) -> dict:
        q = select(Vehicle).where(
            or_(
                Vehicle.make.ilike(f"%{query}%"),
                Vehicle.model.ilike(f"%{query}%"),
                Vehicle.category.ilike(f"%{query}%"),
                Vehicle.engine_type.ilike(f"%{query}%"),
            )
        )
        total = await db.scalar(select(func.count()).select_from(q.subquery()))
        rows = await db.fetch_all(q.order_by(desc(Vehicle.year)).limit(page_size * 3))
        items = [
            {
                "id": str(r.id), "owner_id": str(r.owner_id) if r.owner_id else None,
                "title": f"{r.make} {r.model}", "make": r.make,
                "model": r.model, "year": r.year, "category": r.category,
                "horsepower": r.horsepower, "top_speed_kmh": r.top_speed_kmh,
                "engine_type": r.engine_type,
                "created_at": str(r.created_at) if r.created_at else "",
            }
            for r in rows
        ]
        items = await self._rank_results(items, query, popularity_field="horsepower")
        return {"data": items[:page_size], "total": total or 0}

    async def search_posts(self, query: str, page: int = 1, page_size: int = 10) -> dict:
        q = select(SocialPost).where(
            SocialPost.content.ilike(f"%{query}%")
        )
        total = await db.scalar(select(func.count()).select_from(q.subquery()))
        rows = await db.fetch_all(q.order_by(desc(SocialPost.engagement_score)).limit(page_size * 3))
        items = [
            {
                "id": str(r.id), "user_id": str(r.user_id),
                "title": (r.content or "")[:100], "content": r.content,
                "post_type": r.post_type, "like_count": r.like_count,
                "comment_count": r.comment_count, "share_count": r.share_count,
                "engagement": r.engagement_score or 0,
                "created_at": str(r.created_at) if r.created_at else "",
            }
            for r in rows
        ]
        items = await self._rank_results(items, query, engagement_field="like_count")
        return {"data": items[:page_size], "total": total or 0}

    async def search_jobs(self, query: str, page: int = 1, page_size: int = 10) -> dict:
        q = select(RecruitmentJob).where(
            or_(
                RecruitmentJob.title.ilike(f"%{query}%"),
                RecruitmentJob.description.ilike(f"%{query}%"),
                RecruitmentJob.category.ilike(f"%{query}%"),
                RecruitmentJob.skills.any(query.lower()),
            )
        )
        total = await db.scalar(select(func.count()).select_from(q.subquery()))
        rows = await db.fetch_all(q.order_by(desc(RecruitmentJob.is_featured)).limit(page_size * 3))
        items = [
            {
                "id": str(r.id), "company_id": str(r.company_id),
                "title": r.title, "category": r.category,
                "job_type": r.job_type, "location": r.location,
                "is_remote": r.is_remote, "salary_min": r.salary_min,
                "salary_max": r.salary_max, "experience_level": r.experience_level,
                "skills": r.skills or [], "application_count": r.application_count,
                "created_at": str(r.created_at) if r.created_at else "",
            }
            for r in rows
        ]
        items = await self._rank_results(items, query, popularity_field="application_count")
        return {"data": items[:page_size], "total": total or 0}

    async def get_suggestions(self, query: str, limit: int = 5) -> list[str]:
        if len(query) < 2:
            return []
        cache_key = f"search:suggest:{query.lower()}:{limit}"
        cached = await redis_manager.get("search", cache_key)
        if cached:
            return cached

        suggestions = set()
        for table, col in [
            (RiderProfile.category, RiderProfile.category),
            (CompanyProfile.company_name, CompanyProfile.company_name),
            (Vehicle.make, Vehicle.make),
            (Vehicle.model, Vehicle.model),
        ]:
            try:
                rows = await db.fetch_all(
                    select(col).where(col.ilike(f"{query}%")).limit(limit)
                )
                for r in rows:
                    val = r[0] if hasattr(r, '__getitem__') else str(r)
                    if val and str(val).lower().startswith(query.lower()):
                        suggestions.add(str(val)[:50])
            except Exception:
                pass

        result = list(suggestions)[:limit]
        await redis_manager.set("search", cache_key, result, ttl=600)
        return result


global_search = GlobalSearchEngine()
