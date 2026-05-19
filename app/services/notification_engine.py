import logging
from typing import Any, Optional
from uuid import UUID
from datetime import datetime, timedelta

from app.core.database import db
from app.core.redis_manager import redis_manager
from app.models.notification import Notification, NotificationPreference, NotificationPriority
from app.models.media import ContentScore
from app.models.rider import RiderProfile
from app.models.ranking import RiderRanking
from app.models.sponsorship import SponsorshipDeal
from app.models.recruitment import JobApplication
from sqlalchemy import select, desc, func

logger = logging.getLogger("7963.notification_engine")


class NotificationEngine:
    PRIORITY_MAP = {
        "sponsorship_offer": "high",
        "sponsorship_update": "high",
        "live_alert": "high",
        "ranking_change": "high",
        "viral_content": "high",

        "new_follower": "medium",
        "job_application": "medium",
        "application_update": "medium",
        "live_milestone": "medium",
        "comment": "medium",
        "like": "medium",

        "recommendation": "low",
        "system": "low",
        "welcome": "low",
    }

    async def send_notification(self, user_id: str, event_type: str,
                                  title: str, body: Optional[str] = None,
                                  data: Optional[dict] = None,
                                  action_url: Optional[str] = None) -> Notification:
        priority = self.PRIORITY_MAP.get(event_type, "medium")

        prefs = await db.fetch_one(
            select(NotificationPreference).where(NotificationPreference.user_id == user_id)
        )

        notif = Notification(
            user_id=user_id,
            event_type=event_type,
            priority=priority,
            title=title,
            body=body,
            data=data or {},
            action_url=action_url,
        )
        async with db.get_session() as session:
            session.add(notif)
            await session.commit()
            await session.refresh(notif)

        await self._deliver_websocket(user_id, notif)

        if prefs and prefs.push_enabled and priority == "high":
            await self._deliver_push(user_id, notif)

        return notif

    async def send_bulk_notification(self, user_ids: list[str], event_type: str,
                                      title: str, body: Optional[str] = None,
                                      data: Optional[dict] = None):
        notifications = []
        for uid in user_ids:
            priority = self.PRIORITY_MAP.get(event_type, "medium")
            notifications.append(Notification(
                user_id=uid, event_type=event_type,
                priority=priority, title=title,
                body=body, data=data or {},
            ))
        async with db.get_session() as session:
            session.add_all(notifications)
            await session.commit()

    async def _deliver_websocket(self, user_id: str, notif: Notification):
        channel = f"user:{user_id}:notifications"
        await redis_manager.publish(channel, {
            "type": "notification",
            "id": str(notif.id),
            "event_type": notif.event_type,
            "priority": notif.priority,
            "title": notif.title,
            "body": notif.body,
            "action_url": notif.action_url,
            "data": notif.data,
            "created_at": str(notif.created_at),
        })

    async def _deliver_push(self, user_id: str, notif: Notification):
        logger.info(f"Push notification to {user_id}: {notif.title}")

    async def get_notifications(self, user_id: str, page: int = 1,
                                  page_size: int = 20,
                                  unread_only: bool = False) -> dict:
        q = select(Notification).where(Notification.user_id == user_id)
        if unread_only:
            q = q.where(Notification.is_read == False)
        q = q.order_by(desc(Notification.created_at))

        total = await db.scalar(select(func.count()).select_from(q.subquery()))
        rows = await db.fetch_all(q.offset((page - 1) * page_size).limit(page_size))

        return {
            "data": [
                {
                    "id": str(r.id),
                    "event_type": r.event_type,
                    "priority": r.priority,
                    "title": r.title,
                    "body": r.body,
                    "is_read": r.is_read,
                    "action_url": r.action_url,
                    "data": r.data,
                    "created_at": r.created_at.isoformat() if r.created_at else None,
                }
                for r in rows
            ],
            "total": total or 0,
            "unread": await db.scalar(
                select(func.count()).where(
                    Notification.user_id == user_id,
                    Notification.is_read == False,
                )
            ) or 0,
        }

    async def mark_read(self, user_id: str, notification_id: str):
        async with db.get_session() as session:
            notif = await session.get(Notification, notification_id)
            if notif and str(notif.user_id) == str(user_id):
                notif.is_read = True
                notif.read_at = func.now()
                await session.commit()
                return True
        return False

    async def mark_all_read(self, user_id: str):
        async with db.get_session() as session:
            result = await session.execute(
                select(Notification).where(
                    Notification.user_id == user_id,
                    Notification.is_read == False,
                )
            )
            for notif in result.scalars():
                notif.is_read = True
                notif.read_at = func.now()
            await session.commit()

    async def get_unread_count(self, user_id: str) -> int:
        return await db.scalar(
            select(func.count()).where(
                Notification.user_id == user_id,
                Notification.is_read == False,
            )
        ) or 0

    # ── Event-based notification triggers ──────────────────────

    async def notify_new_follower(self, followed_user_id: str, follower_name: str):
        await self.send_notification(
            followed_user_id, "new_follower",
            f"{follower_name} started following you",
            body="New follower alert",
            action_url="/profile",
        )

    async def notify_viral_content(self, user_id: str, content_id: str, content_type: str):
        await self.send_notification(
            user_id, "viral_content",
            "Your content is going viral!",
            body=f"Your {content_type} is getting huge engagement",
            data={"content_id": content_id, "content_type": content_type},
            action_url=f"/{content_type}/{content_id}",
        )

    async def notify_sponsorship_offer(self, rider_user_id: str, company_name: str, deal_title: str, deal_id: str):
        await self.send_notification(
            rider_user_id, "sponsorship_offer",
            f"New sponsorship offer from {company_name}",
            body=deal_title,
            data={"deal_id": deal_id},
            action_url=f"/dashboard/user/rider/sponsorship",
            priority="high",
        )

    async def notify_ranking_change(self, rider_user_id: str, rider_name: str,
                                      prev_rank: int, new_rank: int, category: str):
        if prev_rank != new_rank and new_rank < prev_rank:
            change = f"+{prev_rank - new_rank}" if new_rank < prev_rank else f"-{new_rank - prev_rank}"
            await self.send_notification(
                rider_user_id, "ranking_change",
                f"Ranking update: #{new_rank} in {category} ({change})",
                body=f"You moved up in {category} rankings",
                data={"category": category, "prev_rank": prev_rank, "new_rank": new_rank},
                action_url="/leaderboard",
            )

    async def notify_live_milestone(self, user_id: str, stream_title: str, milestone: str):
        await self.send_notification(
            user_id, "live_milestone",
            f"Live milestone: {milestone}",
            body=stream_title,
            data={"milestone": milestone},
            action_url="/dashboard/user/rider/live",
        )

    async def notify_application_update(self, rider_user_id: str, job_title: str, status: str):
        await self.send_notification(
            rider_user_id, "application_update",
            f"Application {status}: {job_title}",
            body=f"Your application status changed to {status}",
        )

    async def create_preferences(self, user_id: str) -> NotificationPreference:
        prefs = NotificationPreference(user_id=user_id)
        async with db.get_session() as session:
            session.add(prefs)
            await session.commit()
            await session.refresh(prefs)
        return prefs


notification_engine = NotificationEngine()
