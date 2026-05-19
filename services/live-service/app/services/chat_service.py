import json
import re

from app.models.live import StreamChatMessage


class ChatService:
    def __init__(self):
        self._redis = None
        self._toxic_patterns = [
            re.compile(r"\b(spam|buy now|click here|subscribe)\b", re.IGNORECASE),
            re.compile(r"\b(hate|kill|die|stupid|idiot)\b", re.IGNORECASE),
        ]
        self._muted_users = {}
        self._banned_users = set()

    async def _get_redis(self):
        if self._redis is None:
            import redis.asyncio as aioredis
            from app.config import settings
            self._redis = aioredis.from_url(settings.REDIS_URL, decode_responses=True)
        return self._redis

    async def send_message(self, db, stream_id: str, user_id: str, text: str) -> StreamChatMessage | None:
        if user_id in self._banned_users:
            return None
        if user_id in self._muted_users:
            muted_until = self._muted_users[user_id]
            from datetime import datetime, timezone
            if datetime.now(timezone.utc).timestamp() < muted_until:
                return None
            del self._muted_users[user_id]

        mod_result = await self.moderate_message(text)
        message = StreamChatMessage(
            stream_id=stream_id,
            user_id=user_id,
            text=text,
            is_moderated=mod_result["action"] != "allow",
            moderation_action=mod_result["action"],
        )
        db.add(message)
        await db.flush()

        try:
            r = await self._get_redis()
            payload = {
                "id": message.id,
                "stream_id": stream_id,
                "user_id": user_id,
                "text": text if mod_result["action"] == "allow" else "[moderated]",
                "created_at": message.created_at.isoformat() if message.created_at else None,
            }
            await r.publish(f"chat:{stream_id}", json.dumps(payload, default=str))
        except Exception:
            pass

        return message

    async def get_messages(self, db, stream_id: str, page: int = 1, page_size: int = 50) -> dict:
        from sqlalchemy import select, func, desc
        query = select(StreamChatMessage).where(StreamChatMessage.stream_id == stream_id)
        count_query = select(func.count()).select_from(StreamChatMessage).where(StreamChatMessage.stream_id == stream_id)
        total_result = await db.execute(count_query)
        total = total_result.scalar()
        query = query.order_by(desc(StreamChatMessage.created_at)).offset((page - 1) * page_size).limit(page_size)
        result = await db.execute(query)
        messages = result.scalars().all()
        return {
            "data": [self._message_to_dict(m) for m in messages],
            "total": total,
            "page": page,
            "page_size": page_size,
        }

    async def moderate_message(self, text: str) -> dict:
        for pattern in self._toxic_patterns:
            if pattern.search(text):
                return {"action": "block", "reason": "Toxic content detected"}
        if len(text) > 500:
            return {"action": "warn", "reason": "Message too long"}
        if len(text) < 1:
            return {"action": "block", "reason": "Empty message"}
        return {"action": "allow"}

    def mute_user(self, stream_id: str, user_id: str, duration_minutes: int) -> None:
        from datetime import datetime, timezone, timedelta
        expiry = (datetime.now(timezone.utc) + timedelta(minutes=duration_minutes)).timestamp()
        self._muted_users[user_id] = expiry

    def ban_user(self, stream_id: str, user_id: str) -> None:
        self._banned_users.add(user_id)

    def _message_to_dict(self, m: StreamChatMessage) -> dict:
        return {
            "id": m.id,
            "stream_id": m.stream_id,
            "user_id": m.user_id,
            "text": m.text,
            "is_moderated": m.is_moderated,
            "moderation_action": m.moderation_action,
            "created_at": m.created_at.isoformat() if m.created_at else None,
        }
