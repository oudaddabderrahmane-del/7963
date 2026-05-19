import asyncio
import logging
from datetime import datetime, timezone
from dataclasses import dataclass, field
from typing import Any

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from common_pkg.database.session import async_session_maker
from common_pkg.models.vehicles import Company, VehicleModel, Track
from app.config import settings
from app.importers.base_importer import ImportResult

logger = logging.getLogger("import_engine")


@dataclass
class ImportJob:
    source: str
    importer_type: str
    status: str = "pending"
    result: ImportResult | None = None
    started_at: datetime | None = None
    completed_at: datetime | None = None
    error: str | None = None
    kwargs: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        return {
            "source": self.source,
            "importer_type": self.importer_type,
            "status": self.status,
            "result": {
                "imported": self.result.imported if self.result else 0,
                "updated": self.result.updated if self.result else 0,
                "skipped": self.result.skipped if self.result else 0,
                "failed": self.result.failed if self.result else 0,
                "errors": self.result.errors[:10] if self.result else [],
            } if self.result else None,
            "started_at": self.started_at.isoformat() if self.started_at else None,
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
            "error": self.error,
        }


class ImportEngine:
    def __init__(self):
        self.job_history: list[ImportJob] = []
        self._running = False
        self._max_retries = 5

    async def run_import(
        self,
        source: str,
        importer_type: str = "auto",
        **kwargs,
    ) -> ImportJob:
        job = ImportJob(source=source, importer_type=importer_type, kwargs=kwargs)
        job.started_at = datetime.now(timezone.utc)
        job.status = "running"

        logger.info("Starting import job: source=%s type=%s", source, importer_type)

        for attempt in range(self._max_retries):
            try:
                importer = self._create_importer(importer_type)
                if importer is None:
                    job.status = "failed"
                    job.error = f"Unknown importer type: {importer_type}"
                    break

                result = await importer.run(source=source, **kwargs)
                job.result = result

                if result.failed == 0 or attempt >= self._max_retries - 1:
                    job.status = "completed"
                    break
                else:
                    wait = 2 ** attempt
                    logger.warning(
                        "Import attempt %d had %d failures, retrying in %ds",
                        attempt + 1, result.failed, wait,
                    )
                    await asyncio.sleep(wait)

            except Exception as e:
                logger.exception("Import job failed (attempt %d/%d): %s", attempt + 1, self._max_retries, e)
                job.error = str(e)
                if attempt < self._max_retries - 1:
                    wait = 2 ** attempt
                    await asyncio.sleep(wait)
                else:
                    job.status = "failed"

        job.completed_at = datetime.now(timezone.utc)
        if job.status != "failed":
            job.status = "completed"

        self.job_history.append(job)
        if len(self.job_history) > 100:
            self.job_history = self.job_history[-100:]

        await self._post_import(job)
        return job

    def _create_importer(self, importer_type: str) -> Any | None:
        from app.importers import (
            CarCompanyImporter, VehicleModelImporter,
            MotorcycleImporter, TruckImporter,
            CyclingImporter, TrackImporter,
        )
        mapping = {
            "car_company": CarCompanyImporter(),
            "vehicle_model": VehicleModelImporter(),
            "motorcycle": MotorcycleImporter(),
            "truck": TruckImporter(),
            "cycling": CyclingImporter(),
            "track": TrackImporter(),
            "auto": None,
        }
        if importer_type == "auto":
            source_map = {
                "wikipedia_cars": VehicleModelImporter(),
                "wikipedia_bikes": MotorcycleImporter(),
                "wikipedia_trucks": TruckImporter(),
                "wikipedia_tracks": TrackImporter(),
                "wikipedia_cycling": CyclingImporter(),
                "companies": CarCompanyImporter(),
                "demo_seed": VehicleModelImporter(),
            }
            return source_map.get(importer_type, VehicleModelImporter())
        return mapping.get(importer_type)

    async def _post_import(self, job: ImportJob) -> None:
        if job.status != "completed" or not job.result:
            return
        if job.result.imported > 0 or job.result.updated > 0:
            try:
                from app.services.search_indexer import search_indexer
                await search_indexer.reindex_all()
                logger.info("Search reindexed after import")
            except Exception as e:
                logger.warning("Post-import reindex failed: %s", e)
            try:
                from app.services.cache_service import cache_service
                from app.services.database_service import DatabaseService
                async with async_session_maker() as session:
                    await cache_service.warm(DatabaseService(session))
                logger.info("Cache warmed after import")
            except Exception as e:
                logger.warning("Post-import cache warm failed: %s", e)

    async def run_all(self) -> list[ImportJob]:
        jobs = []
        for source in ["wikipedia_cars", "wikipedia_bikes", "wikipedia_trucks", "wikipedia_cycling"]:
            job = await self.run_import(source=source, importer_type="auto")
            jobs.append(job)
        track_job = await self.run_import(source="wikipedia_tracks", importer_type="track")
        jobs.append(track_job)
        return jobs

    async def get_stats(self) -> dict:
        async with async_session_maker() as session:
            companies = (await session.execute(
                select(func.count(Company.id)).where(Company.is_active == True)
            )).scalar() or 0
            models = (await session.execute(
                select(func.count(VehicleModel.id)).where(VehicleModel.is_active == True)
            )).scalar() or 0
            tracks = (await session.execute(
                select(func.count(Track.id)).where(Track.is_active == True)
            )).scalar() or 0

            cats = (await session.execute(
                select(VehicleModel.category, func.count(VehicleModel.id).label("cnt"))
                .where(VehicleModel.is_active == True, VehicleModel.category.isnot(None))
                .group_by(VehicleModel.category).order_by(func.count(VehicleModel.id).desc()).limit(10)
            )).all()

            top_hp = (await session.execute(
                select(VehicleModel.model_name, VehicleModel.horsepower)
                .where(VehicleModel.is_active == True, VehicleModel.horsepower.isnot(None))
                .order_by(VehicleModel.horsepower.desc()).limit(5)
            )).all()

            by_source = (await session.execute(
                select(VehicleModel.import_source, func.count(VehicleModel.id).label("cnt"))
                .where(VehicleModel.is_active == True, VehicleModel.import_source.isnot(None))
                .group_by(VehicleModel.import_source)
            )).all()

        return {
            "companies": companies,
            "models": models,
            "tracks": tracks,
            "top_categories": [{"category": c[0], "count": c[1]} for c in cats],
            "top_hp_models": [{"name": m[0], "hp": m[1]} for m in top_hp],
            "by_source": {s[0]: s[1] for s in by_source},
            "total_jobs": len(self.job_history),
            "last_jobs": [j.to_dict() for j in self.job_history[-5:]],
        }

    async def get_jobs(self, page: int = 1, page_size: int = 20) -> list[dict]:
        start = (page - 1) * page_size
        return [j.to_dict() for j in self.job_history[start:start + page_size]]


import_engine = ImportEngine()
