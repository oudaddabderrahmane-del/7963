import uuid
from typing import List, Optional

from sqlalchemy import Select, func, select, text
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from app.models.social_graph import Follow, Team, TeamMember


class FollowService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def follow(self, follower_id: uuid.UUID, following_id: uuid.UUID) -> Follow:
        existing = await self.is_following(follower_id, following_id)
        if existing:
            raise ValueError("Already following this user")
        if follower_id == following_id:
            raise ValueError("Cannot follow yourself")
        follow = Follow(follower_id=follower_id, following_id=following_id)
        self.db.add(follow)
        await self.db.commit()
        await self.db.refresh(follow)
        return follow

    async def unfollow(self, follower_id: uuid.UUID, following_id: uuid.UUID) -> bool:
        result = await self.db.execute(
            select(Follow).where(
                Follow.follower_id == follower_id,
                Follow.following_id == following_id,
            )
        )
        follow = result.scalar_one_or_none()
        if not follow:
            return False
        await self.db.delete(follow)
        await self.db.commit()
        return True

    async def is_following(self, follower_id: uuid.UUID, following_id: uuid.UUID) -> bool:
        result = await self.db.execute(
            select(Follow).where(
                Follow.follower_id == follower_id,
                Follow.following_id == following_id,
            )
        )
        return result.scalar_one_or_none() is not None

    async def get_followers(self, user_id: uuid.UUID, limit: int = 20, offset: int = 0) -> List[dict]:
        stmt = (
            select(Follow)
            .where(Follow.following_id == user_id)
            .offset(offset)
            .limit(limit)
            .order_by(Follow.created_at.desc())
        )
        result = await self.db.execute(stmt)
        follows = result.scalars().all()
        return [
            {
                "id": f.id,
                "follower_id": f.follower_id,
                "following_id": f.following_id,
                "created_at": f.created_at.isoformat() if f.created_at else None,
            }
            for f in follows
        ]

    async def get_following(self, user_id: uuid.UUID, limit: int = 20, offset: int = 0) -> List[dict]:
        stmt = (
            select(Follow)
            .where(Follow.follower_id == user_id)
            .offset(offset)
            .limit(limit)
            .order_by(Follow.created_at.desc())
        )
        result = await self.db.execute(stmt)
        follows = result.scalars().all()
        return [
            {
                "id": f.id,
                "follower_id": f.follower_id,
                "following_id": f.following_id,
                "created_at": f.created_at.isoformat() if f.created_at else None,
            }
            for f in follows
        ]

    async def get_follower_count(self, user_id: uuid.UUID) -> int:
        result = await self.db.execute(
            select(func.count()).select_from(Follow).where(Follow.following_id == user_id)
        )
        return result.scalar()

    async def get_following_count(self, user_id: uuid.UUID) -> int:
        result = await self.db.execute(
            select(func.count()).select_from(Follow).where(Follow.follower_id == user_id)
        )
        return result.scalar()

    async def get_mutual_follows(self, user_id_1: uuid.UUID, user_id_2: uuid.UUID) -> List[uuid.UUID]:
        result = await self.db.execute(
            text(
                """
                SELECT f1.following_id FROM follows f1
                INNER JOIN follows f2 ON f1.following_id = f2.following_id
                WHERE f1.follower_id = :uid1 AND f2.follower_id = :uid2
                """
            ),
            {"uid1": user_id_1, "uid2": user_id_2},
        )
        return [row[0] for row in result.fetchall()]

    async def get_follow_suggestions(self, user_id: uuid.UUID, limit: int = 10) -> List[uuid.UUID]:
        following_subq = select(Follow.following_id).where(Follow.follower_id == user_id).scalar_subquery()
        suggestions = set()
        mutuals = await self.db.execute(
            text(
                """
                SELECT DISTINCT f2.following_id FROM follows f1
                JOIN follows f2 ON f1.following_id = f2.follower_id
                WHERE f1.follower_id = :uid
                AND f2.following_id NOT IN (SELECT following_id FROM follows WHERE follower_id = :uid)
                AND f2.following_id != :uid
                LIMIT :lim
                """
            ),
            {"uid": user_id, "lim": limit},
        )
        for row in mutuals.fetchall():
            suggestions.add(row[0])
        teams_result = await self.db.execute(
            text(
                """
                SELECT DISTINCT tm2.user_id FROM team_members tm1
                JOIN team_members tm2 ON tm1.team_id = tm2.team_id
                WHERE tm1.user_id = :uid
                AND tm2.user_id NOT IN (SELECT following_id FROM follows WHERE follower_id = :uid)
                AND tm2.user_id != :uid
                LIMIT :lim
                """
            ),
            {"uid": user_id, "lim": limit},
        )
        for row in teams_result.fetchall():
            suggestions.add(row[0])
        return list(suggestions)[:limit]
