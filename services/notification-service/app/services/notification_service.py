from datetime import datetime, timezone

from app.models.notification import Notification, NotificationPreference


class NotificationService:
    PRIORITY_LEVELS = {"high": 0, "medium": 1, "low": 2}

    def __init__(self):
        self._redis = None

    async def _get_redis(self):
        if self._redis is None:
            import redis.asyncio as aioredis
            from app.config import settings
            self._redis = aioredis.from_url(settings.REDIS_URL, decode_responses=True)
        return self._redis

    async def send_notification(self, db, user_id: str, event_type: str, title: str,
                                body: str | None = None, priority: str = "medium",
                                action_url: str | None = None, data: dict | None = None) -> Notification:
        notification = Notification(
            user_id=user_id,
            event_type=event_type,
            priority=priority,
            title=title,
            body=body,
            action_url=action_url,
            data=data,
        )
        db.add(notification)
        await db.flush()
        await self._deliver_websocket(user_id, notification)
        pref = await self._get_preferences_internal(db, user_id)
        if pref and pref.push_enabled:
            await self._deliver_push(user_id, notification)
        if pref and pref.email_enabled and priority == "high":
            await self._deliver_email(user_id, notification)
        return notification

    async def broadcast_notification(self, db, event_type: str, title: str,
                                     body: str | None = None, priority: str = "medium") -> int:
        from sqlalchemy import text as sa_text
        rows = await db.execute(sa_text("SELECT id FROM users WHERE is_active = true"))
        user_ids = [row[0] for row in rows.fetchall()]
        for uid in user_ids:
            notification = Notification(
                user_id=uid,
                event_type=event_type,
                priority=priority,
                title=title,
                body=body,
            )
            db.add(notification)
            await self._deliver_websocket(uid, notification)
        return len(user_ids)

    async def get_notifications(self, db, user_id: str, page: int = 1,
                                page_size: int = 20, unread_only: bool = False) -> dict:
        from sqlalchemy import select, func, desc
        query = select(Notification).where(Notification.user_id == user_id)
        count_query = select(func.count()).select_from(Notification).where(Notification.user_id == user_id)
        if unread_only:
            query = query.where(Notification.is_read == False)
            count_query = count_query.where(Notification.is_read == False)
        total_query = select(func.count()).select_from(Notification).where(Notification.user_id == user_id)
        total_result = await db.execute(total_query)
        total = total_result.scalar()
        unread_result = await db.execute(
            select(func.count()).select_from(Notification).where(Notification.user_id == user_id, Notification.is_read == False)
        )
        unread = unread_result.scalar()
        query = query.order_by(desc(Notification.created_at)).offset((page - 1) * page_size).limit(page_size)
        result = await db.execute(query)
        notifications = result.scalars().all()
        return {
            "data": [self._notification_to_dict(n) for n in notifications],
            "total": total,
            "unread": unread,
            "page": page,
            "page_size": page_size,
        }

    async def get_unread_count(self, db, user_id: str) -> int:
        from sqlalchemy import select, func
        result = await db.execute(
            select(func.count()).select_from(Notification).where(Notification.user_id == user_id, Notification.is_read == False)
        )
        return result.scalar()

    async def mark_read(self, db, notification_id: str, user_id: str) -> bool:
        from sqlalchemy import select
        result = await db.execute(
            select(Notification).where(Notification.id == notification_id, Notification.user_id == user_id)
        )
        notification = result.scalar_one_or_none()
        if not notification:
            return False
        notification.is_read = True
        notification.read_at = datetime.now(timezone.utc)
        return True

    async def mark_all_read(self, db, user_id: str) -> int:
        from sqlalchemy import select, update
        result = await db.execute(
            select(Notification).where(Notification.user_id == user_id, Notification.is_read == False)
        )
        notifications = result.scalars().all()
        now = datetime.now(timezone.utc)
        for n in notifications:
            n.is_read = True
            n.read_at = now
        return len(notifications)

    async def delete_notification(self, db, notification_id: str, user_id: str) -> bool:
        from sqlalchemy import select
        result = await db.execute(
            select(Notification).where(Notification.id == notification_id, Notification.user_id == user_id)
        )
        notification = result.scalar_one_or_none()
        if not notification:
            return False
        await db.delete(notification)
        return True

    async def get_preferences(self, db, user_id: str) -> NotificationPreference:
        pref = await self._get_preferences_internal(db, user_id)
        if not pref:
            pref = NotificationPreference(user_id=user_id)
            db.add(pref)
            await db.flush()
        return pref

    async def update_preferences(self, db, user_id: str, data: dict) -> NotificationPreference:
        pref = await self._get_preferences_internal(db, user_id)
        if not pref:
            pref = NotificationPreference(user_id=user_id)
            db.add(pref)
        if "email" in data:
            pref.email_enabled = data["email"]
        if "push" in data:
            pref.push_enabled = data["push"]
        if "in_app" in data:
            pref.in_app_enabled = data["in_app"]
        if "digest" in data:
            pref.digest_frequency = data["digest"]
        if "quiet_hours" in data:
            qh = data["quiet_hours"]
            pref.quiet_hours_start = qh.get("start")
            pref.quiet_hours_end = qh.get("end")
        await db.flush()
        return pref

    async def _get_preferences_internal(self, db, user_id: str) -> NotificationPreference | None:
        from sqlalchemy import select
        result = await db.execute(
            select(NotificationPreference).where(NotificationPreference.user_id == user_id)
        )
        return result.scalar_one_or_none()

    async def _deliver_websocket(self, user_id: str, notification: Notification) -> None:
        try:
            r = await self._get_redis()
            payload = self._notification_to_dict(notification)
            import json
            await r.publish(f"notifications:{user_id}", json.dumps(payload, default=str))
        except Exception:
            pass

    async def _deliver_push(self, user_id: str, notification: Notification) -> None:
        pass

    async def _deliver_email(self, user_id: str, notification: Notification) -> None:
        pass

    def _notification_to_dict(self, n: Notification) -> dict:
        return {
            "id": n.id,
            "user_id": n.user_id,
            "event_type": n.event_type,
            "priority": n.priority,
            "title": n.title,
            "body": n.body,
            "is_read": n.is_read,
            "action_url": n.action_url,
            "data": n.data,
            "created_at": n.created_at.isoformat() if n.created_at else None,
        }
