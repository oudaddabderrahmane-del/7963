import logging
from typing import Any, Optional
from collections import defaultdict

from app.core.database import db
from app.core.redis_manager import redis_manager
from app.core.vector_store import embedding_service
from app.models.identity import IdentityGraph, UserBehaviorEvent
from app.models.rider import RiderProfile
from app.models.user import User
from sqlalchemy import select, func, desc

logger = logging.getLogger("7963.identity_graph")


class IdentityGraphService:
    async def get_or_create_graph(self, user_id: str) -> IdentityGraph:
        existing = await db.fetch_one(
            select(IdentityGraph).where(IdentityGraph.user_id == user_id)
        )
        if existing:
            return existing

        user = await db.fetch_one(select(User).where(User.id == user_id))
        graph = IdentityGraph(
            user_id=user_id,
            user_role=user.role if user else "fan",
        )
        async with db.get_session() as session:
            session.add(graph)
            await session.commit()
            await session.refresh(graph)
        return graph

    async def track_event(self, user_id: str, event_type: str, event_category: str,
                           target_id: Optional[str] = None,
                           target_type: Optional[str] = None,
                           event_value: float = 1.0,
                           session_id: Optional[str] = None,
                           metadata_json: Optional[dict] = None):
        event = UserBehaviorEvent(
            user_id=user_id,
            event_type=event_type,
            event_category=event_category,
            target_id=target_id,
            target_type=target_type,
            event_value=event_value,
            session_id=session_id,
            metadata_json=metadata_json or {},
        )
        async with db.get_session() as session:
            session.add(event)
            await session.commit()

        await self._update_graph_from_events(user_id)

    async def _update_graph_from_events(self, user_id: str):
        events = await db.fetch_all(
            select(UserBehaviorEvent)
            .where(UserBehaviorEvent.user_id == user_id)
            .order_by(desc(UserBehaviorEvent.created_at))
            .limit(1000)
        )

        if not events:
            return

        category_counts = defaultdict(int)
        type_counts = defaultdict(int)
        watch_time_total = 0.0
        session_times = defaultdict(list)

        for e in events:
            category_counts[e.event_category] += 1
            type_counts[e.event_type] += 1
            if e.event_type in ("watch", "watch_time"):
                watch_time_total += e.event_value or 1
            if e.session_id:
                session_times[e.session_id].append(e.created_at)

        sorted_categories = sorted(category_counts.items(), key=lambda x: x[1], reverse=True)
        top_interests = [cat for cat, _ in sorted_categories[:10]]
        preferred_types = [etype for etype, _ in sorted(type_counts.items(), key=lambda x: x[1], reverse=True)[:5]]

        avg_session_duration = 0.0
        if session_times:
            durations = []
            for sid, times in session_times.items():
                if len(times) >= 2:
                    delta = (max(times) - min(times)).total_seconds() / 60
                    durations.append(delta)
            if durations:
                avg_session_duration = sum(durations) / len(durations)

        embedding_text = " ".join(top_interests + preferred_types)
        try:
            embedding = await embedding_service.embed(embedding_text)
        except Exception:
            embedding = []

        async with db.get_session() as session:
            graph = await session.get(IdentityGraph, user_id)
            if not graph:
                return

            graph.interest_categories = top_interests
            graph.preferred_content_types = preferred_types
            graph.avg_session_duration_minutes = round(avg_session_duration, 2)
            graph.total_watch_time_minutes = round(watch_time_total, 2)
            graph.embedding_vector = embedding
            graph.graph_version = (graph.graph_version or 0) + 1
            graph.last_active_at = func.now()
            await session.commit()

        rider = await db.fetch_one(
            select(RiderProfile).where(RiderProfile.user_id == user_id)
        )
        if rider:
            category = rider.category or ""
            skill = "beginner"
            if (rider.total_races or 0) > 50 and (rider.rider_score or 0) > 70:
                skill = "professional"
            elif (rider.total_races or 0) > 10:
                skill = "intermediate"
            async with db.get_session() as session:
                graph = await session.get(IdentityGraph, user_id)
                if graph:
                    graph.skill_level = skill
                    graph.performance_score = rider.rider_score or 0
                    graph.consistency_rating = rider.consistency_score or 0
                    await session.commit()

        cache_key = f"identity:graph:{user_id}"
        await redis_manager.set("identity", cache_key, {
            "interests": top_interests,
            "preferred_types": preferred_types,
            "skill_level": skill if rider else "unknown",
            "avg_session": avg_session_duration,
        }, ttl=3600)

    async def get_graph_snapshot(self, user_id: str) -> dict[str, Any]:
        cache_key = f"identity:graph:{user_id}"
        cached = await redis_manager.get("identity", cache_key)
        if cached:
            return cached

        graph = await self.get_or_create_graph(user_id)
        snapshot = {
            "interests": graph.interest_categories or [],
            "preferred_types": graph.preferred_content_types or [],
            "skill_level": graph.skill_level or "beginner",
            "performance_score": graph.performance_score or 0,
            "avg_session_minutes": graph.avg_session_duration_minutes or 0,
            "total_watch_minutes": graph.total_watch_time_minutes or 0,
            "engagement_frequency": graph.engagement_frequency or "medium",
        }
        await redis_manager.set("identity", cache_key, snapshot, ttl=300)
        return snapshot

    async def get_recommendation_context(self, user_id: str) -> dict[str, Any]:
        graph = await self.get_graph_snapshot(user_id)
        return {
            "interest_categories": graph.get("interests", [])[:5],
            "content_types": graph.get("preferred_types", [])[:3],
            "skill_level": graph.get("skill_level", "beginner"),
            "score": graph.get("performance_score", 0),
        }


identity_graph_service = IdentityGraphService()
