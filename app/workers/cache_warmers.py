import asyncio
import logging
import time
from typing import List, Optional

from celery import group
from app.workers.celery_app import celery_app
from app.core.redis_manager import redis_manager
from app.core.pickle_engine import pickle_engine
from app.core.elasticsearch_manager import es_manager
from app.core.database import db
from app.config import settings, PICKLE_CATEGORIES

logger = logging.getLogger("7963.cache_warmers")


@celery_app.task(bind=True)
def warm_trending_cache(self):
    from app.services.trending import trending_service
    categories = ["vehicles", "videos", "products", "news", "projects"]

    async def _warm():
        for cat in categories:
            try:
                await trending_service.get_trending(cat, force_refresh=True)
                logger.info(f"Warmed trending cache: {cat}")
            except Exception as e:
                logger.error(f"Trending warm error {cat}: {e}")

    loop = asyncio.get_event_loop()
    loop.run_until_complete(_warm())
    return {"warmed_categories": categories}


@celery_app.task(bind=True)
def warm_pickle_cache(self):
    async def _warm():
        for category in PICKLE_CATEGORIES:
            try:
                await pickle_engine._preload_category(category)
            except Exception as e:
                logger.error(f"Pickle warm error {category}: {e}")

    loop = asyncio.get_event_loop()
    loop.run_until_complete(_warm())
    return {"warmed_categories": PICKLE_CATEGORIES}


@celery_app.task(bind=True)
def warm_top_search_queries(self, limit: int = 100):
    async def _warm():
        popular_queries = [
            "sports car", "motorcycle", "truck", "SUV", "electric",
            "helmet", "tires", "racing", "drift", "offroad",
        ]
        for query in popular_queries:
            from app.services.search_engine import search_engine
            try:
                await search_engine.search_all(query, page=1, size=10)
                logger.debug(f"Warmed search cache: {query}")
            except Exception as e:
                logger.error(f"Search warm error {query}: {e}")

    loop = asyncio.get_event_loop()
    loop.run_until_complete(_warm())
    return {"warmed_queries": limit}


@celery_app.task(bind=True)
def warm_popular_entities(self, limit: int = 100):
    async def _warm():
        try:
            for model_name, index_name in [
                ("vehicles", Vehicle),
                ("products", Product),
                ("videos", Video),
            ]:
                try:
                    table = index_name.__table__
                    rows = await db.fetch_all(
                        table.select()
                        .order_by(table.c.popularity_score.desc())
                        .limit(limit)
                    )
                    for row in rows:
                        key = str(row.id)
                        pickle_engine.set(model_name, key, dict(row._mapping))
                    logger.info(f"Warmed {model_name}: {len(rows)} entities")
                except Exception as e:
                    logger.error(f"Entity warm error {model_name}: {e}")
        finally:
            pass

    from app.models.vehicle import Vehicle
    from app.models.product import Product
    from app.models.video import Video

    loop = asyncio.get_event_loop()
    loop.run_until_complete(_warm())
    return {"warmed_limit": limit}


@celery_app.task
def full_cache_warm():
    tasks = group([
        warm_trending_cache.s(),
        warm_pickle_cache.s(),
        warm_top_search_queries.s(),
        warm_popular_entities.s(),
    ])
    result = tasks.apply_async()
    logger.info("Full cache warm started")
    return {"task_count": len(tasks.tasks)}
