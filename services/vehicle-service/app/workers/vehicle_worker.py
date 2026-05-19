import asyncio
from datetime import datetime, timezone

from celery import Celery

from app.config import settings

celery_app = Celery(
    "vehicle_worker",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL,
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
)


@celery_app.task(bind=True, max_retries=3)
def import_seed_data(self):
    async def _run():
        from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
        engine = create_async_engine(settings.DATABASE_URL, echo=False)
        async_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
        async with async_session() as db:
            from app.services.importer_service import ImporterService
            svc = ImporterService(db)
            mfr = await svc.import_manufacturers()
            veh = await svc.import_vehicles()
            trk = await svc.import_tracks()
            return {"manufacturers": mfr, "vehicles": veh, "tracks": trk}
    loop = asyncio.new_event_loop()
    result = loop.run_until_complete(_run())
    loop.close()
    return result


@celery_app.task(bind=True, max_retries=3)
def calculate_rankings(self):
    async def _run():
        from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
        engine = create_async_engine(settings.DATABASE_URL, echo=False)
        async_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
        async with async_session() as db:
            from app.models.vehicle import LapTime, Vehicle
            from sqlalchemy import func, select
            result = await db.execute(
                select(
                    LapTime.vehicle_id,
                    func.min(LapTime.time_seconds).label("best_time"),
                )
                .group_by(LapTime.vehicle_id)
            )
            rows = result.fetchall()
            return {"rankings_calculated": len(rows)}
    loop = asyncio.new_event_loop()
    result = loop.run_until_complete(_run())
    loop.close()
    return result


@celery_app.task(bind=True, max_retries=3)
def sync_telemetry_analytics(self):
    async def _run():
        from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
        engine = create_async_engine(settings.DATABASE_URL, echo=False)
        async_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
        async with async_session() as db:
            from app.models.vehicle import TelemetrySession
            from sqlalchemy import func, select
            result = await db.execute(
                select(
                    func.count(TelemetrySession.id),
                    func.avg(TelemetrySession.duration_seconds),
                )
            )
            row = result.fetchone()
            return {
                "total_sessions": row[0],
                "avg_duration": float(row[1]) if row[1] else 0,
            }
    loop = asyncio.new_event_loop()
    result = loop.run_until_complete(_run())
    loop.close()
    return result


@celery_app.task(bind=True, max_retries=3)
def generate_vehicle_sitemap(self):
    async def _run():
        from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
        engine = create_async_engine(settings.DATABASE_URL, echo=False)
        async_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
        async with async_session() as db:
            from app.models.vehicle import Track, Vehicle
            from sqlalchemy import select
            vehicles = await db.execute(select(Vehicle.slug))
            tracks = await db.execute(select(Track.slug))
            urls = []
            for (slug,) in vehicles.fetchall():
                urls.append(f"/vehicles/{slug}")
            for (slug,) in tracks.fetchall():
                urls.append(f"/tracks/{slug}")
            return {"sitemap_urls": len(urls)}
    loop = asyncio.new_event_loop()
    result = loop.run_until_complete(_run())
    loop.close()
    return result
