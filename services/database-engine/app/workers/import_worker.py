import logging
from typing import Any, Dict, List

from celery import Celery

from app.config import settings

logger = logging.getLogger(__name__)

app = Celery(
    settings.SERVICE_NAME,
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL,
)

app.conf.update(
    task_serializer="pickle",
    accept_content=["pickle", "json"],
    result_serializer="pickle",
    task_track_started=True,
    task_acks_late=True,
    worker_prefetch_multiplier=1,
)


@app.task(bind=True, max_retries=3, name="build_all_pickles")
def build_all_pickles_task(self) -> Dict[str, Any]:
    from app.services.pickle_service import PickleService

    logger.info("Starting build_all_pickles_task")
    svc = PickleService()
    results: Dict[str, Any] = {}
    vehicle_types = ["cars", "motorcycles", "trucks", "cycling"]

    for vt in vehicle_types:
        try:
            result = import_vehicle_type_task.delay(vt).get(timeout=300)
            results[vt] = result
        except Exception as exc:
            logger.exception("Failed to import %s: %s", vt, exc)
            results[vt] = {"status": "error", "error": str(exc)}

    try:
        rebuild_search_index_task.delay().get(timeout=120)
        results["search_index"] = "built"
    except Exception as exc:
        logger.exception("Search index build failed: %s", exc)
        results["search_index"] = "error"

    try:
        rebuild_recommendations_task.delay().get(timeout=120)
        results["recommendations"] = "built"
    except Exception as exc:
        logger.exception("Recommendations build failed: %s", exc)
        results["recommendations"] = "error"

    if settings.ENABLE_ELASTICSEARCH:
        try:
            export_pickles_to_elasticsearch_task.delay().get(timeout=300)
            results["elasticsearch"] = "exported"
        except Exception as exc:
            logger.exception("ES export failed: %s", exc)
            results["elasticsearch"] = "error"

    logger.info("build_all_pickles_task completed: %s", results)
    return results


@app.task(bind=True, max_retries=3, name="import_vehicle_type")
def import_vehicle_type_task(self, vehicle_type: str) -> Dict[str, Any]:
    from app.services.pickle_service import PickleService

    logger.info("Importing vehicle type: %s", vehicle_type)
    svc = PickleService()
    dummy_data = _generate_dummy_data(vehicle_type)
    metadata = svc.save_pickle(vehicle_type, dummy_data, compress=True)
    logger.info("Imported %s: %d records", vehicle_type, metadata.record_count)
    return {
        "vehicle_type": vehicle_type,
        "record_count": metadata.record_count,
        "file_path": metadata.file_path,
        "status": "success",
    }


@app.task(bind=True, max_retries=3, name="rebuild_search_index")
def rebuild_search_index_task(self) -> Dict[str, Any]:
    from app.services.pickle_service import PickleService
    from app.services.search_engine import SearchEngine

    logger.info("Rebuilding search index")
    svc = PickleService()
    datasets = svc.load_all_to_memory()

    engine = SearchEngine()
    engine.build_search_index(datasets)
    svc.save_pickle("search_index", {
        "inverted_index": engine._inverted_index,
        "tokens": list(engine._all_tokens),
    }, compress=True)
    logger.info("Search index rebuilt with %d tokens", len(engine._all_tokens))
    return {"status": "success", "token_count": len(engine._all_tokens)}


@app.task(bind=True, max_retries=3, name="rebuild_recommendations")
def rebuild_recommendations_task(self) -> Dict[str, Any]:
    from app.services.pickle_service import PickleService
    from app.services.recommendation_engine import RecommendationEngine

    logger.info("Rebuilding recommendations")
    svc = PickleService()
    datasets = svc.load_all_to_memory()

    engine = RecommendationEngine()
    engine.build_recommendations(datasets)

    popular = engine.get_popular_items(datasets, limit=100)
    trending = engine.get_trending_scores(datasets)

    svc.save_pickle("recommendations", {
        "popular": [p.model_dump() for p in popular],
        "trending": [t.model_dump() for t in trending],
    }, compress=True)
    logger.info("Recommendations rebuilt: %d popular, %d trending", len(popular), len(trending))
    return {"status": "success", "popular_count": len(popular), "trending_count": len(trending)}


@app.task(bind=True, max_retries=3, name="rebuild_trending")
def rebuild_trending_task(self) -> Dict[str, Any]:
    from app.services.pickle_service import PickleService
    from app.services.recommendation_engine import RecommendationEngine

    logger.info("Rebuilding trending scores")
    svc = PickleService()
    datasets = svc.load_all_to_memory()

    engine = RecommendationEngine()
    trending = engine.get_trending_scores(datasets)

    svc.save_pickle("trending", [t.model_dump() for t in trending], compress=True)
    logger.info("Trending scores computed for %d items", len(trending))
    return {"status": "success", "item_count": len(trending)}


@app.task(bind=True, max_retries=3, name="optimize_images")
def optimize_images_task(self) -> Dict[str, Any]:
    import os

    from app.services.image_pipeline import ImagePipeline

    logger.info("Optimizing images")
    pipeline = ImagePipeline()
    optimized = 0
    converted = 0

    if os.path.exists(settings.IMAGE_DIR):
        for fname in os.listdir(settings.IMAGE_DIR):
            fpath = os.path.join(settings.IMAGE_DIR, fname)
            if not os.path.isfile(fpath):
                continue
            if fname.lower().endswith((".jpg", ".jpeg")):
                pipeline.optimize_image(fpath)
                optimized += 1
            if fname.lower().endswith((".jpg", ".jpeg", ".png")):
                pipeline.convert_to_webp(fpath)
                converted += 1
            pipeline.generate_thumbnail(fpath)

    logger.info("Image optimization done: %d optimized, %d converted", optimized, converted)
    return {"status": "success", "optimized": optimized, "converted": converted}


@app.task(bind=True, max_retries=3, name="validate_pickles")
def validate_pickles_task(self) -> Dict[str, Any]:
    from app.services.pickle_service import PickleService

    logger.info("Validating pickles")
    svc = PickleService()
    pickles = svc.list_pickles()
    results: Dict[str, Any] = {"valid": 0, "invalid": 0, "errors": []}

    for p in pickles:
        try:
            data = svc.load_pickle(p.name, use_cache=False)
            expected = list if p.record_count > 0 else object
            if svc.validate_pickle(data, expected):
                results["valid"] += 1
            else:
                results["invalid"] += 1
                results["errors"].append(f"{p.name}: validation failed")
        except Exception as exc:
            results["invalid"] += 1
            results["errors"].append(f"{p.name}: {exc!s}")

    logger.info("Validation complete: %d valid, %d invalid", results["valid"], results["invalid"])
    return results


@app.task(bind=True, max_retries=3, name="export_pickles_to_elasticsearch")
def export_pickles_to_elasticsearch_task(self) -> Dict[str, Any]:
    from elasticsearch import Elasticsearch

    from app.services.pickle_service import PickleService
    from app.services.search_engine import SearchEngine

    logger.info("Exporting pickles to Elasticsearch")
    svc = PickleService()
    datasets = svc.load_all_to_memory()

    try:
        es_client = Elasticsearch(settings.ELASTICSEARCH_URL)
        if not es_client.ping():
            raise ConnectionError("Elasticsearch not reachable")
        engine = SearchEngine(es_client=es_client)
        engine.index_in_elasticsearch(datasets)
        logger.info("Exported %d datasets to Elasticsearch", len(datasets))
        return {"status": "success", "datasets_exported": len(datasets)}
    except Exception as exc:
        logger.exception("Elasticsearch export failed: %s", exc)
        raise self.retry(exc=exc, countdown=60)


def _generate_dummy_data(vehicle_type: str) -> List[dict]:
    import uuid

    types_map = {
        "cars": "car",
        "motorcycles": "motorcycle",
        "trucks": "truck",
        "cycling": "cycling",
    }
    vtype = types_map.get(vehicle_type, "car")
    return [
        {
            "id": str(uuid.uuid4()),
            "name": f"Sample {vtype.title()} {i}",
            "slug": f"sample-{vtype}-{i}",
            "type": "vehicle",
            "vehicle_type": vtype,
            "company": "Sample Manufacturer",
            "company_id": None,
            "country": "Japan",
            "year": 2020 + (i % 5),
            "hp": 200.0 + i * 10,
            "torque_nm": 250.0 + i * 8,
            "top_speed_kmh": 200.0 + i * 5,
            "zero_to_hundred": 5.0 - i * 0.1,
            "weight_kg": 1400.0 + i * 20,
            "engine": "V8",
            "transmission": "Automatic",
            "drivetrain": "AWD",
            "category": "Sports",
            "body_type": "Coupe",
            "fuel_type": "Gasoline",
            "image_url": None,
            "gallery": [],
            "description": f"A sample {vtype} for testing.",
            "rarity": "common",
            "tags": ["sample", vtype],
            "search_text": f"sample {vtype} {i} sports japanese",
            "is_electric": False,
            "msrp_usd": 50000.0 + i * 2000,
            "created_at": "2024-01-01T00:00:00Z",
            "variants": [],
            "metadata": {},
        }
        for i in range(10)
    ]
