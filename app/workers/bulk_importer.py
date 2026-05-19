import asyncio
import csv
import io
import json
import logging
import time
from typing import (Any, Dict, List, Optional, Tuple)
from pathlib import Path
import orjson

from celery import group, chord, chain
from app.workers.celery_app import celery_app
from app.core.database import db
from app.core.elasticsearch_manager import es_manager
from app.config import settings

logger = logging.getLogger("7963.bulk_importer")


@celery_app.task(bind=True, max_retries=3, acks_late=True)
def bulk_import_vehicles(self, records: List[Dict],
                          batch_size: int = 500):
    from app.models.vehicle import Vehicle
    start = time.time()
    try:
        loop = asyncio.get_event_loop()
        result = loop.run_until_complete(
            db.bulk_insert(Vehicle, records, batch_size=batch_size)
        )
        elapsed = time.time() - start
        logger.info(f"Bulk imported {result} vehicles in {elapsed:.2f}s")
        return {"imported": result, "elapsed": elapsed}
    except Exception as exc:
        logger.error(f"Bulk vehicle import error: {exc}")
        raise self.retry(exc=exc, countdown=60)


@celery_app.task(bind=True, max_retries=3, acks_late=True)
def bulk_import_products(self, records: List[Dict],
                          batch_size: int = 500):
    from app.models.product import Product
    start = time.time()
    try:
        loop = asyncio.get_event_loop()
        result = loop.run_until_complete(
            db.bulk_insert(Product, records, batch_size=batch_size)
        )
        elapsed = time.time() - start
        logger.info(f"Bulk imported {result} products in {elapsed:.2f}s")
        return {"imported": result, "elapsed": elapsed}
    except Exception as exc:
        logger.error(f"Bulk product import error: {exc}")
        raise self.retry(exc=exc, countdown=60)


@celery_app.task(bind=True, max_retries=3, acks_late=True)
def bulk_import_telemetry(self, records: List[Dict],
                           batch_size: int = 1000):
    from app.models.telemetry import Telemetry
    start = time.time()
    try:
        loop = asyncio.get_event_loop()
        result = loop.run_until_complete(
            db.bulk_insert(Telemetry, records, batch_size=batch_size)
        )
        elapsed = time.time() - start
        logger.info(f"Bulk imported {result} telemetry records in {elapsed:.2f}s")
        return {"imported": result, "elapsed": elapsed}
    except Exception as exc:
        logger.error(f"Bulk telemetry import error: {exc}")
        raise self.retry(exc=exc, countdown=30)


@celery_app.task(bind=True, max_retries=3)
def bulk_import_from_csv(self, file_path: str, model_name: str):
    import pandas as pd
    start = time.time()
    try:
        chunks = pd.read_csv(file_path, chunksize=1000)
        total = 0
        tasks = []
        for chunk in chunks:
            records = chunk.replace({float('nan'): None}).to_dict(orient="records")
            if model_name == "vehicles":
                task = bulk_import_vehicles.s(records)
            elif model_name == "products":
                task = bulk_import_products.s(records)
            elif model_name == "telemetry":
                task = bulk_import_telemetry.s(records)
            else:
                logger.error(f"Unknown model: {model_name}")
                return {"error": f"Unknown model: {model_name}"}
            tasks.append(task)
            total += len(records)

        job = group(tasks)
        result = job.apply_async()
        elapsed = time.time() - start
        logger.info(f"CSV import started: {total} records in {elapsed:.2f}s")
        return {"total": total, "file": file_path, "elapsed": elapsed}
    except Exception as exc:
        logger.error(f"CSV import error: {exc}")
        raise self.retry(exc=exc, countdown=60)


@celery_app.task(bind=True, max_retries=3)
def bulk_import_from_jsonl(self, file_path: str, model_name: str):
    start = time.time()
    try:
        records = []
        total = 0
        with open(file_path, "r") as f:
            for line in f:
                if line.strip():
                    records.append(orjson.loads(line))
                    if len(records) >= 1000:
                        if model_name == "vehicles":
                            bulk_import_vehicles.delay(records)
                        elif model_name == "products":
                            bulk_import_products.delay(records)
                        total += len(records)
                        records = []

        if records:
            if model_name == "vehicles":
                bulk_import_vehicles.delay(records)
            elif model_name == "products":
                bulk_import_products.delay(records)
            total += len(records)

        elapsed = time.time() - start
        logger.info(f"JSONL import: {total} records in {elapsed:.2f}s")
        return {"total": total, "file": file_path, "elapsed": elapsed}
    except Exception as exc:
        logger.error(f"JSONL import error: {exc}")
        raise self.retry(exc=exc, countdown=60)


@celery_app.task
def import_chord_callback(results):
    total = sum(r.get("imported", 0) for r in results if r)
    logger.info(f"Chord import complete: {total} total records")
    return {"total_imported": total}
