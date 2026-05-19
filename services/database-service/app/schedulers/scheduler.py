import logging

logger = logging.getLogger("scheduler")

# All schedules are defined in celery_app.py's beat_schedule config.
# This module is auto-discovered by Celery via the `include` setting.
#
# Schedule:
#   Every 24h (00:00 UTC): Import companies, models (cars, bikes, trucks, cycling), tracks
#   Every 6h:              Reindex Elasticsearch
#   Every 1h:              Refresh Redis cache
#
# To start the beat scheduler:
#   celery -A app.celery_app beat --loglevel=info
#
# To start the worker:
#   celery -A app.celery_app worker --loglevel=info --concurrency=4
#
# Combined (dev):
#   celery -A app.celery_app worker --beat --loglevel=info --concurrency=4


SERVICE_NAME = "database-service-scheduler"
SCHEDULE_DESCRIPTION = {
    "daily-auto-import": "Imports companies, vehicle models (cars/bikes/trucks/cycling), and tracks every 24h",
    "reindex-search": "Rebuilds Elasticsearch indices every 6 hours",
    "refresh-cache": "Warms Redis cache with popular models, top companies, trending tracks every hour",
}
