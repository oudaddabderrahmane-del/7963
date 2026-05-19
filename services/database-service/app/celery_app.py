from celery import Celery
from app.config import settings

celery_app = Celery(
    "database-service",
    broker=settings.REDIS_URL.replace("redis://", "redis://"),
    backend=settings.REDIS_URL.replace("redis://", "redis://"),
    include=[
        "app.workers.import_worker",
        "app.schedulers.scheduler",
    ],
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=3600,
    task_soft_time_limit=3000,
    task_acks_late=True,
    worker_prefetch_multiplier=1,
    worker_max_tasks_per_child=200,
    result_expires=86400,
    beat_schedule={
        "daily-auto-import-companies": {
            "task": "app.workers.import_worker.run_auto_import",
            "schedule": 86400.0,
            "args": ["companies"],
        },
        "daily-auto-import-models": {
            "task": "app.workers.import_worker.run_auto_import",
            "schedule": 86400.0,
            "args": ["models"],
        },
        "daily-auto-import-tracks": {
            "task": "app.workers.import_worker.run_auto_import",
            "schedule": 86400.0,
            "args": ["tracks"],
        },
        "reindex-search-every-6h": {
            "task": "app.workers.import_worker.reindex_search",
            "schedule": 21600.0,
        },
        "refresh-cache-hourly": {
            "task": "app.workers.import_worker.refresh_cache",
            "schedule": 3600.0,
        },
    },
)
