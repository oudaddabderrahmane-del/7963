import logging
from celery import chain, group

from app.workers.celery_app import celery_app
from app.services.media_pipeline import media_pipeline
from app.services.feed_engine import feed_ranking_service
from app.services.virality_engine import virality_detector

logger = logging.getLogger("7963.media_tasks")


@celery_app.task(bind=True, max_retries=3, default_retry_delay=10)
def process_media(self, media_id: str):
    try:
        logger.info(f"Processing media {media_id}")
        media_pipeline.process_image(media_id)
        logger.info(f"Media {media_id} processed successfully")
    except Exception as exc:
        logger.error(f"Media processing failed {media_id}: {exc}")
        raise self.retry(exc=exc)


@celery_app.task(bind=True, max_retries=3, default_retry_delay=30)
def transcode_video(self, media_id: str):
    try:
        logger.info(f"Transcoding video {media_id}")
        media_pipeline.process_video(media_id)
        logger.info(f"Video {media_id} transcoded successfully")
    except Exception as exc:
        logger.error(f"Video transcoding failed {media_id}: {exc}")
        raise self.retry(exc=exc)


@celery_app.task
def generate_thumbnail(media_id: str):
    from app.core.database import db
    from app.models.media import MediaFile
    from sqlalchemy import select

    media = db.fetch_one(select(MediaFile).where(MediaFile.id == media_id))
    if media and media.thumbnail_path:
        logger.info(f"Thumbnail exists for {media_id}, skipping")
        return

    try:
        media_pipeline.process_image(media_id)
        logger.info(f"Thumbnail generated for {media_id}")
    except Exception as e:
        logger.error(f"Thumbnail generation failed {media_id}: {e}")


@celery_app.task
def process_media_pipeline(media_id: str):
    chain(
        process_media.s(media_id),
        generate_thumbnail.s(media_id),
    ).delay()


@celery_app.task
def update_content_score(content_id: str, content_type: str):
    import asyncio
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        loop.run_until_complete(
            feed_ranking_service.update_content_score(content_id, content_type)
        )
    finally:
        loop.close()
    logger.info(f"Content score updated for {content_type}:{content_id}")


@celery_app.task
def scan_viral_content():
    import asyncio
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        results = loop.run_until_complete(
            virality_detector.scan_for_viral_content()
        )
        logger.info(f"Viral scan complete: {len(results)} viral items detected")
        return [r.get("content_id") for r in results if r.get("is_viral")]
    except Exception as e:
        logger.error(f"Viral scan failed: {e}")
        return []
    finally:
        loop.close()
