import logging
from celery import Celery
from celery.signals import (worker_init, worker_shutdown,
                              task_prerun, task_postrun,
                              task_failure)
from kombu import Queue, Exchange

from app.config import settings

logger = logging.getLogger("7963.celery")

celery_app = Celery(
    "7963",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
    include=[
        "app.workers.bulk_importer",
        "app.workers.indexer",
        "app.workers.cache_warmers",
        "app.workers.media_tasks",
    ],
)

celery_app.conf.update(
    task_acks_late=settings.celery_task_acks_late,
    task_reject_on_worker_lost=settings.celery_task_reject_on_worker_lost,
    task_queue_max_priority=settings.celery_task_queue_max_priority,
    worker_prefetch_multiplier=settings.celery_worker_prefetch_multiplier,
    worker_max_tasks_per_child=settings.celery_worker_max_tasks_per_child,
    worker_max_memory_per_child_kb=settings.celery_worker_max_memory_per_child_kb,
    task_soft_time_limit=settings.celery_task_soft_time_limit,
    task_hard_time_limit=settings.celery_task_hard_time_limit,
    task_track_started=True,
    task_time_limit=settings.celery_task_hard_time_limit,
    result_expires=86400,
    accept_content=["json", "msgpack"],
    task_serializer="json",
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
)

default_exchange = Exchange("7963", type="topic")

celery_app.conf.task_queues = (
    Queue("default", default_exchange, routing_key="default.#"),
    Queue("high_priority", default_exchange, routing_key="high.#"),
    Queue("bulk_import", default_exchange, routing_key="bulk.#"),
    Queue("indexing", default_exchange, routing_key="index.#"),
    Queue("cache_warm", default_exchange, routing_key="cache.#"),
    Queue("ai_tasks", default_exchange, routing_key="ai.#"),
    Queue("telemetry", default_exchange, routing_key="telemetry.#"),
)

celery_app.conf.task_routes = {
    "app.workers.bulk_importer.*": {"queue": "bulk_import"},
    "app.workers.indexer.*": {"queue": "indexing"},
    "app.workers.cache_warmers.*": {"queue": "cache_warm"},
    "app.workers.ai_worker.*": {"queue": "ai_tasks"},
}


@worker_init.connect
def on_worker_init(**kwargs):
    logger.info("Celery worker initialized")


@worker_shutdown.connect
def on_worker_shutdown(**kwargs):
    logger.info("Celery worker shutting down")


@task_prerun.connect
def on_task_prerun(task_id, task, **kwargs):
    logger.debug(f"Task started: {task.name}[{task_id}]")


@task_postrun.connect
def on_task_postrun(task_id, task, **kwargs):
    logger.debug(f"Task completed: {task.name}[{task_id}]")


@task_failure.connect
def on_task_failure(task_id, exception, traceback, **kwargs):
    logger.error(f"Task failed: {task_id} - {exception}")
