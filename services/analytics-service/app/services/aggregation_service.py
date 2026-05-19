from datetime import date, datetime, timedelta
from typing import Any
from sqlalchemy import select, func, and_, case
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.analytics import AnalyticsEvent, CreatorDailyMetrics, AudienceDemographic


class AnalyticsAggregationService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def aggregate_daily(self, user_id: str, target_date: date) -> CreatorDailyMetrics:
        day_start = datetime.combine(target_date, datetime.min.time())
        day_end = day_start + timedelta(days=1)
        stmt = select(
            func.count().label("total_views"),
            func.count(func.distinct(AnalyticsEvent.session_id)).label("unique_viewers"),
            func.sum(case((AnalyticsEvent.event_type == "view", 1), else_=0)).label("views_count"),
            func.sum(case((AnalyticsEvent.event_type == "like", 1), else_=0)).label("likes"),
            func.sum(case((AnalyticsEvent.event_type == "comment", 1), else_=0)).label("comments"),
            func.sum(case((AnalyticsEvent.event_type == "share", 1), else_=0)).label("shares"),
            func.sum(case((AnalyticsEvent.event_type == "subscribe", 1), else_=0)).label("subscribers_gained"),
            func.sum(case((AnalyticsEvent.event_type == "unsubscribe", 1), else_=0)).label("subscribers_lost"),
        ).where(
            AnalyticsEvent.user_id == user_id,
            AnalyticsEvent.created_at >= day_start,
            AnalyticsEvent.created_at < day_end,
        )
        result = await self.session.execute(stmt)
        row = result.one()

        events_stmt = select(AnalyticsEvent).where(
            AnalyticsEvent.user_id == user_id,
            AnalyticsEvent.created_at >= day_start,
            AnalyticsEvent.created_at < day_end,
        )
        events_result = await self.session.execute(events_stmt)
        events = events_result.scalars().all()

        total_views = row.views_count or 0
        total_likes = row.likes or 0
        total_comments = row.comments or 0
        total_shares = row.shares or 0
        total_sub_gained = row.subscribers_gained or 0
        total_sub_lost = row.subscribers_lost or 0
        watch_time = 0.0
        ctr_sum = 0.0
        ctr_count = 0

        for ev in events:
            meta = ev.metadata or {}
            watch_time += float(meta.get("watch_duration", 0))
            if ev.event_type == "impression" and meta.get("clicked"):
                ctr_sum += 1.0
                ctr_count += 1

        engagement_rate = ((total_likes + total_comments + total_shares) / max(total_views, 1)) * 100
        ctr = (ctr_sum / max(ctr_count, 1)) * 100

        existing_stmt = select(CreatorDailyMetrics).where(
            CreatorDailyMetrics.user_id == user_id,
            func.date(CreatorDailyMetrics.date) == target_date,
        )
        existing_result = await self.session.execute(existing_stmt)
        existing = existing_result.scalar_one_or_none()

        if existing:
            existing.total_views = total_views
            existing.unique_viewers = row.unique_viewers or 0
            existing.watch_time = watch_time
            existing.subscribers_gained = total_sub_gained
            existing.subscribers_lost = total_sub_lost
            existing.likes = total_likes
            existing.comments = total_comments
            existing.shares = total_shares
            existing.engagement_rate = engagement_rate
            existing.ctr = ctr
            await self.session.flush()
            return existing

        metrics = CreatorDailyMetrics(
            user_id=user_id,
            date=day_start,
            total_views=total_views,
            unique_viewers=row.unique_viewers or 0,
            watch_time=watch_time,
            subscribers_gained=total_sub_gained,
            subscribers_lost=total_sub_lost,
            likes=total_likes,
            comments=total_comments,
            shares=total_shares,
            engagement_rate=engagement_rate,
            ctr=ctr,
        )
        self.session.add(metrics)
        await self.session.flush()
        return metrics

    async def aggregate_hourly(self, user_id: str, target_date: date, hour: int) -> dict[str, Any]:
        hour_start = datetime.combine(target_date, datetime.min.time()) + timedelta(hours=hour)
        hour_end = hour_start + timedelta(hours=1)
        stmt = select(
            func.count().label("total"),
            func.sum(case((AnalyticsEvent.event_type == "view", 1), else_=0)).label("views"),
            func.sum(case((AnalyticsEvent.event_type == "like", 1), else_=0)).label("likes"),
            func.sum(case((AnalyticsEvent.event_type == "comment", 1), else_=0)).label("comments"),
            func.sum(case((AnalyticsEvent.event_type == "share", 1), else_=0)).label("shares"),
        ).where(
            AnalyticsEvent.user_id == user_id,
            AnalyticsEvent.created_at >= hour_start,
            AnalyticsEvent.created_at < hour_end,
        )
        result = await self.session.execute(stmt)
        row = result.one()
        return {
            "hour": hour,
            "total_events": row.total or 0,
            "views": row.views or 0,
            "likes": row.likes or 0,
            "comments": row.comments or 0,
            "shares": row.shares or 0,
        }

    async def get_total_views(self, user_id: str, period: str = "all") -> int:
        stmt = select(func.count()).select_from(AnalyticsEvent).where(
            AnalyticsEvent.user_id == user_id,
            AnalyticsEvent.event_type == "view",
        )
        stmt = self._apply_period_filter(stmt, AnalyticsEvent.created_at, period)
        result = await self.session.execute(stmt)
        return result.scalar() or 0

    async def get_unique_viewers(self, user_id: str, period: str = "all") -> int:
        stmt = select(func.count(func.distinct(AnalyticsEvent.session_id))).where(
            AnalyticsEvent.user_id == user_id,
        )
        stmt = self._apply_period_filter(stmt, AnalyticsEvent.created_at, period)
        result = await self.session.execute(stmt)
        return result.scalar() or 0

    async def get_watch_time(self, user_id: str, period: str = "all") -> float:
        stmt = select(AnalyticsEvent).where(
            AnalyticsEvent.user_id == user_id,
            AnalyticsEvent.event_type == "view",
        )
        stmt = self._apply_period_filter(stmt, AnalyticsEvent.created_at, period)
        result = await self.session.execute(stmt)
        events = result.scalars().all()
        total = 0.0
        for ev in events:
            meta = ev.metadata or {}
            total += float(meta.get("watch_duration", 0))
        return total

    async def get_engagement_rate(self, user_id: str, period: str = "all") -> float:
        stmt = select(
            func.sum(case((AnalyticsEvent.event_type == "like", 1), else_=0)).label("likes"),
            func.sum(case((AnalyticsEvent.event_type == "comment", 1), else_=0)).label("comments"),
            func.sum(case((AnalyticsEvent.event_type == "share", 1), else_=0)).label("shares"),
            func.sum(case((AnalyticsEvent.event_type == "view", 1), else_=0)).label("views"),
        ).where(AnalyticsEvent.user_id == user_id)
        stmt = self._apply_period_filter(stmt, AnalyticsEvent.created_at, period)
        result = await self.session.execute(stmt)
        row = result.one()
        views = row.views or 0
        if views == 0:
            return 0.0
        return ((row.likes or 0) + (row.comments or 0) + (row.shares or 0)) / views * 100

    async def get_ctr(self, user_id: str, period: str = "all") -> float:
        stmt = select(AnalyticsEvent).where(
            AnalyticsEvent.user_id == user_id,
            AnalyticsEvent.event_type == "impression",
        )
        stmt = self._apply_period_filter(stmt, AnalyticsEvent.created_at, period)
        result = await self.session.execute(stmt)
        events = result.scalars().all()
        impressions = len(events)
        if impressions == 0:
            return 0.0
        clicks = sum(1 for ev in events if (ev.metadata or {}).get("clicked"))
        return (clicks / impressions) * 100

    async def get_views_over_time(self, user_id: str, period: str = "all") -> list[dict[str, Any]]:
        stmt = select(
            func.date_trunc("day", AnalyticsEvent.created_at).label("day"),
            func.count().label("views"),
        ).where(
            AnalyticsEvent.user_id == user_id,
            AnalyticsEvent.event_type == "view",
        )
        stmt = self._apply_period_filter(stmt, AnalyticsEvent.created_at, period)
        stmt = stmt.group_by(func.date_trunc("day", AnalyticsEvent.created_at)).order_by("day")
        result = await self.session.execute(stmt)
        rows = result.all()
        return [{"date": str(row.day), "views": row.views} for row in rows]

    async def get_watch_time_over_time(self, user_id: str, period: str = "all") -> list[dict[str, Any]]:
        stmt = select(
            func.date_trunc("day", AnalyticsEvent.created_at).label("day"),
            AnalyticsEvent.metadata,
        ).where(
            AnalyticsEvent.user_id == user_id,
            AnalyticsEvent.event_type == "view",
        )
        stmt = self._apply_period_filter(stmt, AnalyticsEvent.created_at, period)
        result = await self.session.execute(stmt)
        rows = result.all()
        buckets: dict[str, float] = {}
        for row in rows:
            day = str(row.day)
            meta = row.metadata or {}
            duration = float(meta.get("watch_duration", 0))
            buckets[day] = buckets.get(day, 0) + duration
        return [{"date": day, "watch_time": total} for day, total in sorted(buckets.items())]

    def _apply_period_filter(self, stmt, column, period: str):
        now = datetime.utcnow()
        if period == "day":
            return stmt.where(column >= now - timedelta(days=1))
        if period == "week":
            return stmt.where(column >= now - timedelta(weeks=1))
        if period == "month":
            return stmt.where(column >= now - timedelta(days=30))
        if period == "year":
            return stmt.where(column >= now - timedelta(days=365))
        return stmt
