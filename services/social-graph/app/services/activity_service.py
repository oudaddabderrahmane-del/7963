import uuid
from typing import Any, Dict, List, Optional

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.social_graph import ActivityEvent, Follow


class ActivityService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def record_activity(
        self, user_id: uuid.UUID, activity_type: str,
        target_type: Optional[str] = None, target_id: Optional[uuid.UUID] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> ActivityEvent:
        activity = ActivityEvent(
            user_id=user_id, activity_type=activity_type,
            target_type=target_type, target_id=target_id,
            metadata=metadata,
        )
        self.db.add(activity)
        await self.db.commit()
        await self.db.refresh(activity)
        return activity

    async def get_activity_feed(self, user_id: uuid.UUID, limit: int = 20, offset: int = 0) -> List[dict]:
        following_subq = select(Follow.following_id).where(Follow.follower_id == user_id).scalar_subquery()
        stmt = (
            select(ActivityEvent)
            .where(ActivityEvent.user_id.in_(following_subq))
            .order_by(ActivityEvent.created_at.desc())
            .offset(offset)
            .limit(limit)
        )
        result = await self.db.execute(stmt)
        activities = result.scalars().all()
        return [
            {
                "id": a.id, "user_id": a.user_id, "activity_type": a.activity_type,
                "target_type": a.target_type, "target_id": str(a.target_id) if a.target_id else None,
                "metadata": a.metadata,
                "created_at": a.created_at.isoformat() if a.created_at else None,
            }
            for a in activities
        ]

    async def get_user_activity(self, user_id: uuid.UUID, limit: int = 20, offset: int = 0) -> List[dict]:
        stmt = (
            select(ActivityEvent)
            .where(ActivityEvent.user_id == user_id)
            .order_by(ActivityEvent.created_at.desc())
            .offset(offset)
            .limit(limit)
        )
        result = await self.db.execute(stmt)
        activities = result.scalars().all()
        return [
            {
                "id": a.id, "activity_type": a.activity_type,
                "target_type": a.target_type, "target_id": str(a.target_id) if a.target_id else None,
                "metadata": a.metadata,
                "created_at": a.created_at.isoformat() if a.created_at else None,
            }
            for a in activities
        ]

    async def get_recent_activities_for_target(
        self, target_type: str, target_id: uuid.UUID, limit: int = 20,
    ) -> List[dict]:
        stmt = (
            select(ActivityEvent)
            .where(
                ActivityEvent.target_type == target_type,
                ActivityEvent.target_id == target_id,
            )
            .order_by(ActivityEvent.created_at.desc())
            .limit(limit)
        )
        result = await self.db.execute(stmt)
        activities = result.scalars().all()
        return [
            {
                "id": a.id, "user_id": a.user_id, "activity_type": a.activity_type,
                "metadata": a.metadata,
                "created_at": a.created_at.isoformat() if a.created_at else None,
            }
            for a in activities
        ]

    async def get_trending_activities(self, limit: int = 20) -> List[dict]:
        stmt = (
            select(
                ActivityEvent.activity_type,
                ActivityEvent.target_type,
                ActivityEvent.target_id,
                func.count().label("count"),
            )
            .group_by(
                ActivityEvent.activity_type,
                ActivityEvent.target_type,
                ActivityEvent.target_id,
            )
            .order_by(func.count().desc())
            .limit(limit)
        )
        result = await self.db.execute(stmt)
        rows = result.fetchall()
        return [
            {
                "activity_type": row.activity_type,
                "target_type": row.target_type,
                "target_id": str(row.target_id) if row.target_id else None,
                "count": row.count,
            }
            for row in rows
        ]
