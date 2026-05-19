import asyncio
import json
import logging

from celery import Celery
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.models.media import MediaFile, MediaStatus
from app.services.transcoding_service import transcode_media, update_media_with_transcode_result
from app.services.moderation_service import auto_moderate

from common_pkg.database.session import get_db

logger = logging.getLogger(__name__)

celery_app = Celery(
    "media-worker",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=7200,
    task_soft_time_limit=6000,
    worker_prefetch_multiplier=1,
)


async def _process_transcode(media_id: str) -> dict:
    async for db in get_db():
        result = await db.execute(select(MediaFile).where(MediaFile.id == media_id))
        media = result.scalar_one_or_none()
        if not media:
            raise ValueError(f"Media {media_id} not found")

        media.status = MediaStatus.PROCESSING.value
        await db.flush()

        try:
            transcode_result = await transcode_media(media.storage_key, media_id)
            await update_media_with_transcode_result(db, media, transcode_result)

            if settings.AUTO_MODERATE:
                try:
                    await auto_moderate(db, media_id)
                except Exception as e:
                    logger.error(f"Moderation failed for {media_id}: {e}")

            return {
                "media_id": media_id,
                "status": "completed",
                "duration": transcode_result.get("metadata", {}).get("duration", 0),
                "variants": len(transcode_result.get("variants", [])),
            }

        except Exception as e:
            media.status = MediaStatus.FAILED.value
            await db.flush()
            logger.error(f"Transcode failed for {media_id}: {e}")
            raise


@celery_app.task(bind=True, max_retries=3, default_retry_delay=60)
def transcode_video(self, media_id: str):
    logger.info(f"Starting transcode for {media_id}")
    try:
        loop = asyncio.get_event_loop()
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
    result = loop.run_until_complete(_process_transcode(media_id))
    logger.info(f"Transcode completed for {media_id}: {json.dumps(result)}")
    return result


@celery_app.task
def generate_thumbnail_task(media_id: str, at_seconds: float = 5.0):
    logger.info(f"Generating thumbnail for {media_id} at {at_seconds}s")


@celery_app.task
def cleanup_temp_files():
    logger.info("Cleaning up temporary files")


if __name__ == "__main__":
    celery_app.start()
