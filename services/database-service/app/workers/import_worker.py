import asyncio
import logging
from celery import Task
from app.celery_app import celery_app
from app.services.import_engine import import_engine
from app.services.search_indexer import search_indexer
from app.services.cache_service import cache_service
from app.services.deduplication_service import dedup_service
from common_pkg.database.session import async_session_maker

logger = logging.getLogger("worker")


class AsyncTask(Task):
    abstract = True
    _loop: asyncio.AbstractEventLoop | None = None

    def run(self, *args, **kwargs):
        try:
            self._loop = asyncio.get_running_loop()
        except RuntimeError:
            self._loop = asyncio.new_event_loop()
            asyncio.set_event_loop(self._loop)
        return self._loop.run_until_complete(self._async_run(*args, **kwargs))

    async def _async_run(self, *args, **kwargs):
        raise NotImplementedError


@celery_app.task(bind=True, max_retries=5, acks_late=True, base=AsyncTask)
async def run_auto_import(self, import_type: str) -> dict:
    logger.info("Auto import starting: %s", import_type)
    try:
        if import_type == "companies":
            job = await import_engine.run_import(
                source="wikipedia_cars", importer_type="car_company"
            )
        elif import_type == "models":
            job = await import_engine.run_import(
                source="wikipedia_cars", importer_type="vehicle_model"
            )
            bike_job = await import_engine.run_import(
                source="wikipedia_bikes", importer_type="motorcycle"
            )
            truck_job = await import_engine.run_import(
                source="wikipedia_trucks", importer_type="truck"
            )
            cycling_job = await import_engine.run_import(
                source="wikipedia_cycling", importer_type="cycling"
            )
            if job.result:
                job.result.merge(bike_job.result)
                job.result.merge(truck_job.result)
                job.result.merge(cycling_job.result)
        elif import_type == "tracks":
            job = await import_engine.run_import(
                source="wikipedia_tracks", importer_type="track"
            )
        else:
            job = await import_engine.run_import(
                source="auto", importer_type="auto"
            )

        result = job.to_dict() if job else {"status": "completed", "error": "No job created"}
        logger.info("Auto import %s complete: %s", import_type, result)
        return result

    except Exception as exc:
        logger.exception("Auto import %s failed: %s", import_type, exc)
        raise self.retry(exc=exc, countdown=60 * (2 ** self.request.retries))


@celery_app.task(bind=True, max_retries=3, acks_late=True, base=AsyncTask)
async def reindex_search(self) -> dict:
    logger.info("Search reindex starting...")
    try:
        result = await search_indexer.reindex_all()
        logger.info("Search reindex complete: %s", result)
        return result
    except Exception as exc:
        logger.exception("Search reindex failed: %s", exc)
        raise self.retry(exc=exc, countdown=120)


@celery_app.task(bind=True, max_retries=3, acks_late=True, base=AsyncTask)
async def refresh_cache(self) -> dict:
    logger.info("Cache refresh starting...")
    try:
        from app.services.database_service import DatabaseService
        async with async_session_maker() as session:
            await cache_service.warm(DatabaseService(session))
        logger.info("Cache refresh complete")
        return {"status": "ok", "cache_warmed": True}
    except Exception as exc:
        logger.exception("Cache refresh failed: %s", exc)
        raise self.retry(exc=exc, countdown=60)


@celery_app.task(bind=True, max_retries=3, base=AsyncTask)
async def check_duplicates(self) -> dict:
    logger.info("Duplicate check starting...")
    try:
        result = await dedup_service.find_and_report()
        logger.info("Duplicate check complete: %s", result)
        return result
    except Exception as exc:
        logger.exception("Duplicate check failed: %s", exc)
        raise self.retry(exc=exc, countdown=300)


@celery_app.task(bind=True, max_retries=5, acks_late=True, base=AsyncTask)
async def process_model_images(self, model_ids: list[str]) -> dict:
    logger.info("Image processing for %d models starting...", len(model_ids))
    from app.importers.vehicle_model_importer import VehicleModelImporter
    processed = 0
    failed = 0
    async with async_session_maker() as session:
        from common_pkg.models.vehicles import VehicleModel
        from sqlalchemy import select
        for mid in model_ids:
            try:
                model = await session.get(VehicleModel, mid)
                if not model or not model.image_url:
                    continue
                from app.services.image_processor import image_processor
                import httpx
                async with httpx.AsyncClient(timeout=30) as client:
                    resp = await client.get(model.image_url)
                    if resp.status_code == 200:
                        result = await image_processor.process_model_image(resp.content, mid)
                        if result:
                            model.image_url = result.get("original") or result.get("large") or model.image_url
                            processed += 1
            except Exception as e:
                logger.warning("Image processing failed for %s: %s", mid, e)
                failed += 1
    await session.commit()
    logger.info("Image processing: %d processed, %d failed", processed, failed)
    return {"processed": processed, "failed": failed}
