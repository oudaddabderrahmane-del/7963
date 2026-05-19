import asyncio
import logging
from datetime import datetime, timedelta, date
from typing import Any
from celery import Celery
from sqlalchemy import select, delete, func, and_
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from app.config import settings
from app.models.analytics import (
    AnalyticsEvent,
    VideoRetention,
    AudienceDemographic,
    RevenueAnalytics,
    LiveAnalytics,
    CreatorDailyMetrics,
    Base,
)

logger = logging.getLogger(__name__)

celery_app = Celery(
    "analytics_worker",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL,
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
)

celery_app.conf.beat_schedule = {
    "aggregate-daily-analytics": {
        "task": "app.workers.analytics_worker.aggregate_daily_analytics",
        "schedule": 300.0,
    },
    "purge-old-data": {
        "task": "app.workers.analytics_worker.purge_old_data",
        "schedule": 86400.0,
    },
    "calculate-viral-scores": {
        "task": "app.workers.analytics_worker.calculate_viral_scores",
        "schedule": 600.0,
    },
}

engine = create_async_engine(settings.DATABASE_URL, echo=False, pool_size=10, max_overflow=20)
async_session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


async def get_session() -> AsyncSession:
    async with async_session_factory() as session:
        yield session


@celery_app.task(bind=True, max_retries=3, soft_time_limit=60)
def aggregate_daily_analytics(self) -> dict[str, Any]:
    async def _run() -> dict[str, Any]:
        yesterday = date.today() - timedelta(days=1)
        async with async_session_factory() as session:
            user_stmt = select(AnalyticsEvent.user_id).distinct().where(
                func.date(AnalyticsEvent.created_at) == yesterday,
            )
            result = await session.execute(user_stmt)
            user_ids = [str(row[0]) for row in result.all()]
            aggregated = 0
            for uid in user_ids:
                try:
                    from app.services.aggregation_service import AnalyticsAggregationService
                    svc = AnalyticsAggregationService(session)
                    await svc.aggregate_daily(uid, yesterday)
                    aggregated += 1
                except Exception as e:
                    logger.error(f"Failed to aggregate for user {uid}: {e}")
            await session.commit()
            return {"users_aggregated": aggregated, "date": str(yesterday)}
    loop = asyncio.new_event_loop()
    try:
        result = loop.run_until_complete(_run())
        return result
    finally:
        loop.close()


@celery_app.task(bind=True, max_retries=3)
def process_event(self, event_data: dict[str, Any]) -> dict[str, Any]:
    async def _run() -> dict[str, Any]:
        async with async_session_factory() as session:
            event = AnalyticsEvent(
                user_id=event_data.get("user_id"),
                video_id=event_data.get("video_id"),
                event_type=event_data.get("event_type", "view"),
                metadata=event_data.get("metadata", {}),
                device_type=event_data.get("device_type"),
                browser=event_data.get("browser"),
                os=event_data.get("os"),
                country=event_data.get("country"),
                city=event_data.get("city"),
                ip_address=event_data.get("ip_address"),
                user_agent=event_data.get("user_agent"),
                referrer=event_data.get("referrer"),
                session_id=event_data.get("session_id"),
            )
            session.add(event)
            await session.commit()
            return {"status": "processed", "event_id": str(event.id)}
    loop = asyncio.new_event_loop()
    try:
        return loop.run_until_complete(_run())
    finally:
        loop.close()


@celery_app.task(bind=True, max_retries=3)
def generate_retention_data(self, video_id: str) -> dict[str, Any]:
    async def _run() -> dict[str, Any]:
        async with async_session_factory() as session:
            stmt = select(VideoRetention).where(VideoRetention.video_id == video_id)
            result = await session.execute(stmt)
            records = result.scalars().all()
            return {
                "video_id": video_id,
                "records": len(records),
                "avg_completion": float(
                    sum(r.completion_percentage for r in records) / max(len(records), 1)
                ),
            }
    loop = asyncio.new_event_loop()
    try:
        return loop.run_until_complete(_run())
    finally:
        loop.close()


@celery_app.task(bind=True, max_retries=3)
def calculate_viral_scores(self) -> dict[str, Any]:
    async def _run() -> dict[str, Any]:
        recent = datetime.utcnow() - timedelta(hours=48)
        async with async_session_factory() as session:
            stmt = select(AnalyticsEvent.video_id).distinct().where(
                AnalyticsEvent.created_at >= recent,
            )
            result = await session.execute(stmt)
            video_ids = [str(row[0]) for row in result.all() if row[0]]
            from app.services.ai_analytics import AIAnalyticsService
            svc = AIAnalyticsService(session)
            scores = []
            for vid in video_ids[:50]:
                try:
                    score = await svc.predict_viral_score(vid)
                    scores.append(score)
                except Exception as e:
                    logger.error(f"Viral score failed for {vid}: {e}")
            return {"videos_scored": len(scores)}
    loop = asyncio.new_event_loop()
    try:
        return loop.run_until_complete(_run())
    finally:
        loop.close()


@celery_app.task(bind=True, max_retries=3)
def purge_old_data(self) -> dict[str, Any]:
    async def _run() -> dict[str, Any]:
        cutoff = datetime.utcnow() - timedelta(days=settings.RETENTION_DAYS)
        deleted = {}
        async with async_session_factory() as session:
            for model, name in [
                (AnalyticsEvent, "analytics_events"),
                (VideoRetention, "video_retention"),
                (AudienceDemographic, "audience_demographics"),
                (RevenueAnalytics, "revenue_analytics"),
                (LiveAnalytics, "live_analytics"),
                (CreatorDailyMetrics, "creator_daily_metrics"),
            ]:
                stmt = delete(model).where(model.created_at < cutoff)
                result = await session.execute(stmt)
                deleted[name] = result.rowcount
            await session.commit()
            return {"deleted": deleted, "cutoff_date": str(cutoff.date())}
    loop = asyncio.new_event_loop()
    try:
        return loop.run_until_complete(_run())
    finally:
        loop.close()
