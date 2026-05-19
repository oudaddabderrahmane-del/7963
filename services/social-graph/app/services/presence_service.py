import json
import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

import redis.asyncio as aioredis
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.models.social_graph import Follow, Presence


class PresenceService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.redis = None

    async def _get_redis(self) -> aioredis.Redis:
        if self.redis is None:
            self.redis = aioredis.from_url(settings.REDIS_URL, decode_responses=True)
        return self.redis

    async def update_presence(
        self, user_id: uuid.UUID, status: str = "online",
        device: Optional[str] = None, custom_status: Optional[str] = None,
        is_live: bool = False,
    ) -> dict:
        r = await self._get_redis()
        now = datetime.now(timezone.utc).isoformat()
        data = {
            "user_id": str(user_id), "status": status,
            "device": device, "custom_status": custom_status,
            "is_live": is_live, "last_seen": now,
        }
        await r.set(f"presence:{user_id}", json.dumps(data))
        await r.expire(f"presence:{user_id}", 300)
        await r.publish("presence:updates", json.dumps(data))

        result = await self.db.execute(
            select(Presence).where(Presence.user_id == user_id)
        )
        presence = result.scalar_one_or_none()
        if presence:
            presence.status = status
            presence.last_seen = datetime.now(timezone.utc)
            presence.device = device
            presence.custom_status = custom_status
            presence.is_live = is_live
        else:
            presence = Presence(
                user_id=user_id, status=status, device=device,
                custom_status=custom_status, is_live=is_live,
            )
            self.db.add(presence)
        await self.db.commit()
        return data

    async def get_presence(self, user_id: uuid.UUID) -> Optional[dict]:
        r = await self._get_redis()
        cached = await r.get(f"presence:{user_id}")
        if cached:
            return json.loads(cached)
        result = await self.db.execute(
            select(Presence).where(Presence.user_id == user_id)
        )
        presence = result.scalar_one_or_none()
        if not presence:
            return None
        data = {
            "user_id": str(presence.user_id), "status": presence.status,
            "device": presence.device, "custom_status": presence.custom_status,
            "is_live": presence.is_live,
            "last_seen": presence.last_seen.isoformat() if presence.last_seen else None,
        }
        await r.set(f"presence:{user_id}", json.dumps(data), ex=300)
        return data

    async def get_friends_presence(self, user_id: uuid.UUID) -> List[dict]:
        following_subq = select(Follow.following_id).where(
            Follow.follower_id == user_id
        ).scalar_subquery()
        result = await self.db.execute(
            select(Presence).where(Presence.user_id.in_(following_subq))
        )
        presences = result.scalars().all()
        return [
            {
                "user_id": str(p.user_id), "status": p.status,
                "device": p.device, "custom_status": p.custom_status,
                "is_live": p.is_live,
                "last_seen": p.last_seen.isoformat() if p.last_seen else None,
            }
            for p in presences
        ]

    async def get_online_friends(self, user_id: uuid.UUID) -> List[dict]:
        all_friends = await self.get_friends_presence(user_id)
        return [f for f in all_friends if f["status"] in ("online", "busy")]

    async def set_offline(self, user_id: uuid.UUID) -> None:
        r = await self._get_redis()
        await r.delete(f"presence:{user_id}")
        result = await self.db.execute(
            select(Presence).where(Presence.user_id == user_id)
        )
        presence = result.scalar_one_or_none()
        if presence:
            presence.status = "offline"
            presence.last_seen = datetime.now(timezone.utc)
            await self.db.commit()
        data = {"user_id": str(user_id), "status": "offline"}
        await r.publish("presence:updates", json.dumps(data))

    async def get_online_count(self) -> int:
        r = await self._get_redis()
        keys = await r.keys("presence:*")
        count = 0
        for key in keys:
            val = await r.get(key)
            if val:
                data = json.loads(val)
                if data.get("status") in ("online", "busy"):
                    count += 1
        return count
