import asyncio
import logging
import time
from typing import Dict, List, Optional

from celery import group
from app.workers.celery_app import celery_app
from app.core.elasticsearch_manager import es_manager
from app.core.database import db
from app.config import settings

logger = logging.getLogger("7963.indexer")


@celery_app.task(bind=True, max_retries=3, acks_late=True)
def index_vehicle(self, vehicle_id: str):
    from app.models.vehicle import Vehicle
    start = time.time()
    try:
        loop = asyncio.get_event_loop()
        row = loop.run_until_complete(
            db.fetch_one(
                Vehicle.__table__.select().where(Vehicle.id == vehicle_id)
            )
        )
        if row:
            vehicle = Vehicle(**row._mapping)
            doc = vehicle.to_search_document()
            loop.run_until_complete(
                es_manager.index_document("vehicles", vehicle_id, doc)
            )
            elapsed = time.time() - start
            logger.debug(f"Indexed vehicle {vehicle_id} in {elapsed*1000:.0f}ms")
            return {"indexed": vehicle_id, "elapsed": elapsed}
        return {"error": "not_found"}
    except Exception as exc:
        logger.error(f"Index vehicle error {vehicle_id}: {exc}")
        raise self.retry(exc=exc, countdown=30)


@celery_app.task(bind=True, max_retries=3, acks_late=True)
def index_product(self, product_id: str):
    from app.models.product import Product
    try:
        loop = asyncio.get_event_loop()
        row = loop.run_until_complete(
            db.fetch_one(
                Product.__table__.select().where(Product.id == product_id)
            )
        )
        if row:
            product = Product(**row._mapping)
            doc = product.to_search_document()
            loop.run_until_complete(
                es_manager.index_document("products", product_id, doc)
            )
            return {"indexed": product_id}
        return {"error": "not_found"}
    except Exception as exc:
        logger.error(f"Index product error {product_id}: {exc}")
        raise self.retry(exc=exc, countdown=30)


@celery_app.task(bind=True, max_retries=3, acks_late=True)
def index_video(self, video_id: str):
    from app.models.video import Video
    try:
        loop = asyncio.get_event_loop()
        row = loop.run_until_complete(
            db.fetch_one(
                Video.__table__.select().where(Video.id == video_id)
            )
        )
        if row:
            video = Video(**row._mapping)
            doc = video.to_search_document()
            loop.run_until_complete(
                es_manager.index_document("videos", video_id, doc)
            )
            return {"indexed": video_id}
        return {"error": "not_found"}
    except Exception as exc:
        logger.error(f"Index video error {video_id}: {exc}")
        raise self.retry(exc=exc, countdown=30)


@celery_app.task(bind=True, max_retries=1)
def reindex_all_vehicles(self):
    from app.models.vehicle import Vehicle
    try:
        loop = asyncio.get_event_loop()
        rows = loop.run_until_complete(
            db.fetch_all(Vehicle.__table__.select())
        )
        documents = []
        for row in rows:
            vehicle = Vehicle(**row._mapping)
            documents.append(vehicle.to_search_document())

        loop.run_until_complete(
            es_manager.bulk_index("vehicles", documents)
        )
        logger.info(f"Reindexed all {len(documents)} vehicles")
        return {"reindexed": len(documents)}
    except Exception as exc:
        logger.error(f"Reindex error: {exc}")
        raise self.retry(exc=exc, countdown=60)


@celery_app.task(bind=True, max_retries=1)
def reindex_all_products(self):
    from app.models.product import Product
    try:
        loop = asyncio.get_event_loop()
        rows = loop.run_until_complete(
            db.fetch_all(Product.__table__.select())
        )
        documents = []
        for row in rows:
            product = Product(**row._mapping)
            documents.append(product.to_search_document())

        loop.run_until_complete(
            es_manager.bulk_index("products", documents)
        )
        logger.info(f"Reindexed all {len(documents)} products")
        return {"reindexed": len(documents)}
    except Exception as exc:
        logger.error(f"Reindex error: {exc}")
        raise self.retry(exc=exc, countdown=60)


@celery_app.task
def bulk_index_task(index_name: str, documents: List[Dict]):
    try:
        loop = asyncio.get_event_loop()
        result = loop.run_until_complete(
            es_manager.bulk_index(index_name, documents)
        )
        return result
    except Exception as e:
        logger.error(f"Bulk index error [{index_name}]: {e}")
        return {"success": 0, "errors": len(documents)}
