from prometheus_client import Counter, Histogram, Gauge

REQUESTS_TOTAL = Counter(
    "http_requests_total",
    "Total requests",
    ["service", "method", "endpoint", "status"],
)

REQUEST_DURATION = Histogram(
    "http_request_duration_seconds",
    "Request duration",
    ["service", "method", "endpoint"],
)

AI_INFERENCE_TIME = Histogram(
    "ai_inference_duration_seconds",
    "AI inference time",
    ["service", "model"],
)

DB_QUERY_TIME = Histogram(
    "db_query_duration_seconds",
    "DB query time",
    ["query_type"],
)

CACHE_HITS = Counter(
    "cache_hits_total",
    "Cache hits",
    ["service", "cache_type"],
)

CACHE_MISSES = Counter(
    "cache_misses_total",
    "Cache misses",
    ["service", "cache_type"],
)

ACTIVE_USERS = Gauge(
    "active_users",
    "Active users",
    ["service"],
)

QUEUE_SIZE = Gauge(
    "queue_size",
    "Queue size",
    ["service", "queue_name"],
)
