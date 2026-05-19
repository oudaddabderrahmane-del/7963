import logging
import os
import time
from contextlib import asynccontextmanager
from typing import Any

import prometheus_client
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, PlainTextResponse
from starlette import status

from app.api.routes import router as api_router
from app.config import settings
from app.services.cache_service import CacheService
from app.services.pickle_service import PickleService

logger = logging.getLogger(__name__)

_PICKLE_SERVICE: PickleService | None = None
_CACHE_SERVICE: CacheService | None = None
_DATA_STORE: dict[str, Any] = {}
_START_TIME: float = time.time()

# Prometheus metrics
_request_count = prometheus_client.Counter(
    "http_requests_total", "Total HTTP requests", ["method", "endpoint", "status"],
)
_request_duration = prometheus_client.Histogram(
    "http_request_duration_seconds", "HTTP request duration", ["method", "endpoint"],
)
_active_requests = prometheus_client.Gauge(
    "http_active_requests", "Active HTTP requests",
)


def _init_redis() -> Any | None:
    try:
        import redis as redis_module
        r = redis_module.from_url(settings.REDIS_URL, decode_responses=False)
        r.ping()
        logger.info("Redis connected at %s", settings.REDIS_URL)
        return r
    except Exception as exc:
        logger.warning("Redis not available: %s", exc)
        return None


def _init_elasticsearch() -> Any | None:
    if not settings.ENABLE_ELASTICSEARCH:
        logger.info("Elasticsearch disabled by config")
        return None
    try:
        from elasticsearch import Elasticsearch
        es = Elasticsearch(settings.ELASTICSEARCH_URL)
        if es.ping():
            logger.info("Elasticsearch connected at %s", settings.ELASTICSEARCH_URL)
            return es
        logger.warning("Elasticsearch ping failed")
        return None
    except Exception as exc:
        logger.warning("Elasticsearch not available: %s", exc)
        return None


@asynccontextmanager
async def lifespan(app: FastAPI):
    global _PICKLE_SERVICE, _CACHE_SERVICE, _DATA_STORE

    logger.info("Starting %s...", settings.SERVICE_NAME)

    redis_client = _init_redis()
    _PICKLE_SERVICE = PickleService(redis_client=redis_client)
    _CACHE_SERVICE = CacheService(redis_client=redis_client) if redis_client else None

    _init_elasticsearch()

    os.makedirs(settings.PICKLE_DIR, exist_ok=True)
    os.makedirs(settings.IMAGE_DIR, exist_ok=True)
    os.makedirs(settings.THUMBNAIL_DIR, exist_ok=True)

    logger.info("Loading pickles into memory from %s...", settings.PICKLE_DIR)
    try:
        _DATA_STORE = _PICKLE_SERVICE.load_all_to_memory()
        for name, data in _DATA_STORE.items():
            count = len(data) if isinstance(data, list) else 0
            logger.info("  Loaded dataset '%s': %d records", name, count)
    except Exception as exc:
        logger.warning("Could not load all pickles: %s", exc)
        _DATA_STORE = {}

    logger.info("%s ready", settings.SERVICE_NAME)
    yield

    logger.info("Shutting down %s...", settings.SERVICE_NAME)
    _DATA_STORE.clear()


app = FastAPI(
    title=settings.SERVICE_NAME,
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router)


@app.middleware("http")
async def metrics_middleware(request: Request, call_next):
    _active_requests.inc()
    start = time.time()
    try:
        response = await call_next(request)
        status_code = response.status_code
        _request_count.labels(method=request.method, endpoint=request.url.path, status=status_code).inc()
        return response
    except Exception as exc:
        _request_count.labels(method=request.method, endpoint=request.url.path, status=500).inc()
        raise
    finally:
        duration = time.time() - start
        _request_duration.labels(method=request.method, endpoint=request.url.path).observe(duration)
        _active_requests.dec()


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.exception("Unhandled exception on %s %s", request.method, request.url.path)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "Internal server error", "error": str(exc)},
    )


@app.get("/health")
async def health():
    global _START_TIME
    uptime = time.time() - _START_TIME
    pickle_count = 0
    total_records = 0
    datasets_loaded = list(_DATA_STORE.keys())
    if _PICKLE_SERVICE:
        try:
            pickles = _PICKLE_SERVICE.list_pickles()
            pickle_count = len(pickles)
            total_records = sum(p.record_count for p in pickles)
        except Exception:
            pass
    return {
        "status": "healthy",
        "service": settings.SERVICE_NAME,
        "uptime_seconds": round(uptime, 2),
        "datasets_loaded": datasets_loaded,
        "dataset_count": len(datasets_loaded),
        "total_pickle_count": pickle_count,
        "total_records": total_records,
        "redis_connected": _CACHE_SERVICE is not None,
        "pickle_dir": settings.PICKLE_DIR,
    }


@app.get("/metrics")
async def metrics():
    return PlainTextResponse(
        media_type="text/plain",
        content=prometheus_client.generate_latest().decode("utf-8"),
    )
