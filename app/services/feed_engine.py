import logging
import time
from typing import Any, Optional
from uuid import UUID

from app.config import settings
from app.core.database import db
from app.core.redis_manager import redis_manager
from app.models.social import SocialPost
from app.models.media import ContentScore, EngagementSignal
from app.models.identity import IdentityGraph, UserBehaviorEvent
from app.models.user import UserFollow
from sqlalchemy import select, desc, func, and_

logger = logging.getLogger("7963.feed_engine")


class FeedRankingService:
    FEED_WEIGHTS = {
        "engagement": 0.35,
        "watch_time": 0.25,
        "relevance": 0.20,
        "rider_boost": 0.10,
        "trending_velocity": 0.10,
    }

    async def compute_feed_score(self, content_id: str, content_type: str,
                                  engagement_score: float,
                                  watch_time_score: float,
                                  relevance_score: float,
                                  rider_score: float,
                                  trending_velocity: float) -> float:
        score = (
            engagement_score * self.FEED_WEIGHTS["engagement"]
            + watch_time_score * self.FEED_WEIGHTS["watch_time"]
            + relevance_score * self.FEED_WEIGHTS["relevance"]
            + rider_score * self.FEED_WEIGHTS["rider_boost"]
            + trending_velocity * self.FEED_WEIGHTS["trending_velocity"]
        )
        return round(score, 4)

    async def update_content_score(self, content_id: str, content_type: str):
        signals = await db.fetch_all(
            select(EngagementSignal).where(
                EngagementSignal.content_id == content_id,
                EngagementSignal.content_type == content_type,
            )
        )

        total_engagement = sum(
            s.signal_value or 1.0 for s in signals
            if s.signal_type in ("like", "comment", "share", "save")
        )
        total_watch = sum(
            s.signal_value or 0 for s in signals
            if s.signal_type in ("watch", "view", "watch_time")
        )
        signal_count = len(signals)
        now_ts = time.time()

        recent_signals = [s for s in signals if s.created_at and (now_ts - s.created_at.timestamp()) < 3600]
        trending_velocity = sum(s.signal_value or 1.0 for s in recent_signals) / max(len(recent_signals), 1)

        rider_id = None
        if content_type == "post":
            post = await db.fetch_one(
                select(SocialPost).where(SocialPost.id == content_id)
            )
            if post:
                rider_id = post.user_id

        rider_boost = 0.0
        if rider_id:
            from app.models.rider import RiderProfile
            rider = await db.fetch_one(
                select(RiderProfile).where(RiderProfile.user_id == rider_id)
            )
            if rider:
                rider_boost = (rider.rider_score or 0) / 100.0

        feed_score = await self.compute_feed_score(
            content_id, content_type,
            engagement_score=min(total_engagement / max(signal_count, 1) * 10, 100),
            watch_time_score=min(total_watch / 60, 100),
            relevance_score=50.0,
            rider_score=rider_boost * 100,
            trending_velocity=min(trending_velocity * 20, 100),
        )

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
                    score_obj.feed_score = feed_score
                    score_obj.engagement_score = min(total_engagement / max(signal_count, 1) * 10, 100)
                    score_obj.watch_time_score = min(total_watch / 60, 100)
                    score_obj.rider_boost_score = rider_boost * 100
                    score_obj.trending_velocity = trending_velocity
                    score_obj.score_updated_at = func.now()
            else:
                session.add(ContentScore(
                    content_id=content_id,
                    content_type=content_type,
                    feed_score=feed_score,
                    engagement_score=min(total_engagement / max(signal_count, 1) * 10, 100),
                    watch_time_score=min(total_watch / 60, 100),
                    rider_boost_score=rider_boost * 100,
                    trending_velocity=trending_velocity,
                ))
            await session.commit()

        cache_key = f"feed:score:{content_type}:{content_id}"
        await redis_manager.set("feed", cache_key, feed_score, ttl=120)
        return feed_score

    async def get_personalized_feed(self, user_id: Optional[str], feed_type: str = "trending",
                                     page: int = 1, page_size: int = 20) -> dict:
        cache_key = f"feed:{feed_type}:{user_id or 'anonymous'}:{page}"
        cached = await redis_manager.get("feed", cache_key)
        if cached:
            return cached

        from app.models.social import SocialPost
        from app.models.media import ContentScore
        from app.models.rider import RiderProfile
        from sqlalchemy import outerjoin

        query = (
            select(SocialPost, ContentScore.feed_score, ContentScore.is_viral)
            .outerjoin(ContentScore, and_(
                ContentScore.content_id == SocialPost.id.cast(String),
                ContentScore.content_type == "post",
            ))
            .where(SocialPost.is_active == True)
        )

        if feed_type == "following" and user_id:
            subq = select(UserFollow.following_id).where(UserFollow.follower_id == user_id)
            query = query.where(SocialPost.user_id.in_(subq))

        if feed_type == "trending":
            query = query.order_by(
                desc(func.coalesce(ContentScore.feed_score, 0)),
                desc(SocialPost.created_at)
            )
        elif feed_type == "viral":
            query = query.where(ContentScore.is_viral == True).order_by(desc(ContentScore.virality_score))
        else:
            query = query.order_by(desc(SocialPost.created_at))

        total = await db.scalar(select(func.count()).select_from(query.subquery()))
        rows = await db.fetch_all(query.offset((page - 1) * page_size).limit(page_size))

        results = {
            "success": True,
            "data": [
                {
                    "id": str(r.SocialPost.id),
                    "user_id": str(r.SocialPost.user_id),
                    "content": r.SocialPost.content,
                    "media_urls": r.SocialPost.media_urls or [],
                    "post_type": r.SocialPost.post_type,
                    "like_count": r.SocialPost.like_count,
                    "comment_count": r.SocialPost.comment_count,
                    "share_count": r.SocialPost.share_count,
                    "engagement_score": r.SocialPost.engagement_score,
                    "feed_score": r.feed_score or 0,
                    "is_viral": r.is_viral or False,
                    "created_at": r.SocialPost.created_at.isoformat() if r.SocialPost.created_at else None,
                }
                for r in rows
            ],
            "total": total or 0,
            "page": page,
            "page_size": page_size,
        }

        await redis_manager.set("feed", cache_key, results, ttl=60)
        return results

    async def record_engagement(self, user_id: str, content_id: str,
                                 content_type: str, signal_type: str,
                                 signal_value: float = 1.0,
                                 session_id: Optional[str] = None):
        signal = EngagementSignal(
            user_id=user_id,
            content_id=content_id,
            content_type=content_type,
            signal_type=signal_type,
            signal_value=signal_value,
            session_id=session_id,
        )
        async with db.get_session() as session:
            session.add(signal)
            await session.commit()

        await self.update_content_score(content_id, content_type)

        await redis_manager.delete_pattern("feed", f"feed:*")

    async def get_trending_content(self, limit: int = 20) -> list[dict]:
        rows = await db.fetch_all(
            select(ContentScore)
            .where(ContentScore.is_viral == True)
            .order_by(desc(ContentScore.virality_score))
            .limit(limit)
        )
        return [
            {
                "content_id": r.content_id,
                "content_type": r.content_type,
                "virality_score": r.virality_score,
                "feed_score": r.feed_score,
            }
            for r in rows
        ]


feed_ranking_service = FeedRankingService()
