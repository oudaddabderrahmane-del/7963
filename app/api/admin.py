from fastapi import APIRouter

from app.core.redis_manager import redis_manager
from app.core.pickle_engine import pickle_engine
from app.core.elasticsearch_manager import es_manager
from app.core.database import db
from app.core.vector_store import vector_store
from app.core.async_pipeline import pipeline
from app.core.websocket_manager import ws_manager
from app.utils.compression import json_response

router = APIRouter(prefix="/api/v1/admin", tags=["admin"])


@router.get("/stats")
async def system_stats():
    return json_response({
        "redis": await redis_manager.get_stats(),
        "pickle": pickle_engine.get_stats(),
        "elasticsearch": await es_manager.get_stats(),
        "database": await db.get_stats(),
        "vector_store": await vector_store.get_stats(),
        "pipeline": await pipeline.get_stats(),
        "websocket": await ws_manager.get_stats(),
    })


@router.post("/cache/flush/redis")
async def flush_redis():
    await redis_manager.flush_all()
    return json_response({"message": "Redis cache flushed"})


@router.post("/cache/flush/pickle")
async def flush_pickle():
    await pickle_engine.flush_all()
    return json_response({"message": "Pickle cache flushed"})


@router.post("/cache/flush/all")
async def flush_all_caches():
    await redis_manager.flush_all()
    await pickle_engine.flush_all()
    return json_response({"message": "All caches flushed"})


@router.post("/es/reindex/{index}")
async def reindex_index(index: str):
    from app.workers.indexer import reindex_all_vehicles, reindex_all_products
    if index == "vehicles":
        reindex_all_vehicles.delay()
    elif index == "products":
        reindex_all_products.delay()
    return json_response({"message": f"Reindexing {index} started"})


@router.post("/cache/warm")
async def warm_caches():
    from app.workers.cache_warmers import full_cache_warm
    full_cache_warm.delay()
    return json_response({"message": "Cache warming started in background"})
