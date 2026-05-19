import os
import multiprocessing
from enum import Enum
from typing import Dict, List, Optional, Set, Tuple, Any
from pydantic import BaseSettings, Field, validator


class EnvironmentEnum(str, Enum):
    development = "development"
    staging = "staging"
    production = "production"


class LogLevelEnum(str, Enum):
    debug = "DEBUG"
    info = "INFO"
    warning = "WARNING"
    error = "ERROR"
    critical = "CRITICAL"


class CacheStrategyEnum(str, Enum):
    write_through = "write_through"
    write_behind = "write_behind"
    cache_aside = "cache_aside"
    read_through = "read_through"


class SerializationFormat(str, Enum):
    pickle = "pickle"
    orjson = "orjson"
    msgpack = "msgpack"
    pyarrow = "pyarrow"


class CompressionEnum(str, Enum):
    none = "none"
    gzip = "gzip"
    lz4 = "lz4"
    zstd = "zstd"


class Settings(BaseSettings):
    # Application
    app_name: str = "7963"
    app_version: str = "3.0.0"
    environment: EnvironmentEnum = EnvironmentEnum.production
    debug: bool = False
    log_level: LogLevelEnum = LogLevelEnum.info
    secret_key: str = Field(default="change-me-in-production", env="SECRET_KEY")
    allowed_hosts: List[str] = ["*"]
    cors_origins: List[str] = ["*"]

    # Server
    host: str = Field(default="0.0.0.0", env="HOST")
    port: int = Field(default=8000, env="PORT")
    workers: int = Field(
        default_factory=lambda: multiprocessing.cpu_count() * 2 + 1,
        env="WORKERS"
    )
    max_connections: int = Field(default=1000, env="MAX_CONNECTIONS")
    backlog: int = Field(default=2048, env="BACKLOG")

    # PostgreSQL
    postgres_dsn: str = Field(
        default="postgresql+asyncpg://postgres:postgres@localhost:5432/seven963",
        env="POSTGRES_DSN"
    )
    postgres_pool_size: int = Field(default=50, env="POSTGRES_POOL_SIZE")
    postgres_max_overflow: int = Field(default=100, env="POSTGRES_MAX_OVERFLOW")
    postgres_pool_timeout: int = Field(default=30, env="POSTGRES_POOL_TIMEOUT")
    postgres_pool_recycle: int = Field(default=3600, env="POSTGRES_POOL_RECYCLE")
    postgres_echo: bool = Field(default=False, env="POSTGRES_ECHO")
    postgres_statement_timeout: int = Field(default=30000, env="POSTGRES_STATEMENT_TIMEOUT")
    postgres_query_cache_size: int = Field(default=500, env="POSTGRES_QUERY_CACHE_SIZE")

    # Redis
    redis_dsn: str = Field(
        default="redis://localhost:6379/0",
        env="REDIS_DSN"
    )
    redis_cluster_dsn: str = Field(
        default="redis://localhost:6379/0",
        env="REDIS_CLUSTER_DSN"
    )
    redis_pool_size: int = Field(default=100, env="REDIS_POOL_SIZE")
    redis_max_connections: int = Field(default=200, env="REDIS_MAX_CONNECTIONS")
    redis_socket_timeout: int = Field(default=5, env="REDIS_SOCKET_TIMEOUT")
    redis_socket_connect_timeout: int = Field(default=3, env="REDIS_SOCKET_CONNECT_TIMEOUT")
    redis_retry_on_timeout: bool = Field(default=True, env="REDIS_RETRY_ON_TIMEOUT")
    redis_health_check_interval: int = Field(default=30, env="REDIS_HEALTH_CHECK_INTERVAL")

    # Redis TTL defaults (seconds)
    redis_ttl_api_cache: int = Field(default=300, env="REDIS_TTL_API_CACHE")
    redis_ttl_trending: int = Field(default=60, env="REDIS_TTL_TRENDING")
    redis_ttl_recommendations: int = Field(default=600, env="REDIS_TTL_RECOMMENDATIONS")
    redis_ttl_search: int = Field(default=120, env="REDIS_TTL_SEARCH")
    redis_ttl_session: int = Field(default=86400, env="REDIS_TTL_SESSION")
    redis_ttl_rate_limit: int = Field(default=60, env="REDIS_TTL_RATE_LIMIT")

    # Elasticsearch
    elasticsearch_hosts: List[str] = Field(
        default=["http://localhost:9200"],
        env="ELASTICSEARCH_HOSTS"
    )
    elasticsearch_cloud_id: Optional[str] = Field(default=None, env="ELASTICSEARCH_CLOUD_ID")
    elasticsearch_api_key: Optional[str] = Field(default=None, env="ELASTICSEARCH_API_KEY")
    elasticsearch_username: Optional[str] = Field(default=None, env="ELASTICSEARCH_USERNAME")
    elasticsearch_password: Optional[str] = Field(default=None, env="ELASTICSEARCH_PASSWORD")
    elasticsearch_verify_certs: bool = Field(default=True, env="ELASTICSEARCH_VERIFY_CERTS")
    elasticsearch_max_retries: int = Field(default=3, env="ELASTICSEARCH_MAX_RETRIES")
    elasticsearch_retry_delay: float = Field(default=2.0, env="ELASTICSEARCH_RETRY_DELAY")
    elasticsearch_pool_size: int = Field(default=20, env="ELASTICSEARCH_POOL_SIZE")
    elasticsearch_batch_size: int = Field(default=500, env="ELASTICSEARCH_BATCH_SIZE")
    elasticsearch_number_of_shards: int = Field(default=5, env="ELASTICSEARCH_NUMBER_OF_SHARDS")
    elasticsearch_number_of_replicas: int = Field(default=1, env="ELASTICSEARCH_NUMBER_OF_REPLICAS")
    elasticsearch_refresh_interval: str = Field(default="30s", env="ELASTICSEARCH_REFRESH_INTERVAL")

    # Pickle Cache
    pickle_cache_dir: str = Field(default="data/pickle_cache", env="PICKLE_CACHE_DIR")
    pickle_memory_cache_size: int = Field(default=5000, env="PICKLE_MEMORY_CACHE_SIZE")
    pickle_max_file_size_mb: int = Field(default=500, env="PICKLE_MAX_FILE_SIZE_MB")
    pickle_compression: CompressionEnum = Field(default=CompressionEnum.lz4, env="PICKLE_COMPRESSION")
    pickle_auto_refresh_interval: int = Field(default=3600, env="PICKLE_AUTO_REFRESH_INTERVAL")
    pickle_preload_on_startup: bool = Field(default=True, env="PICKLE_PRELOAD_ON_STARTUP")
    pickle_use_mmap: bool = Field(default=True, env="PICKLE_USE_MMAP")
    pickle_bloom_filter_capacity: int = Field(default=10_000_000, env="PICKLE_BLOOM_FILTER_CAPACITY")
    pickle_bloom_filter_fp_prob: float = Field(default=0.001, env="PICKLE_BLOOM_FILTER_FP_PROB")

    # Vector Store
    vector_store_path: str = Field(default="data/vector_store", env="VECTOR_STORE_PATH")
    vector_dimension: int = Field(default=384, env="VECTOR_DIMENSION")
    vector_index_type: str = Field(default="IVF_FLAT", env="VECTOR_INDEX_TYPE")
    vector_nlist: int = Field(default=100, env="VECTOR_NLIST")
    vector_nprobe: int = Field(default=10, env="VECTOR_NPROBE")
    vector_use_gpu: bool = Field(default=False, env="VECTOR_USE_GPU")

    # AI / ML
    embedding_model: str = Field(
        default="sentence-transformers/all-MiniLM-L6-v2",
        env="EMBEDDING_MODEL"
    )
    embedding_batch_size: int = Field(default=64, env="EMBEDDING_BATCH_SIZE")
    embedding_max_seq_length: int = Field(default=256, env="EMBEDDING_MAX_SEQ_LENGTH")
    recommendation_cache_size: int = Field(default=10000, env="RECOMMENDATION_CACHE_SIZE")
    recommendation_top_k: int = Field(default=20, env="RECOMMENDATION_TOP_K")
    trending_window_minutes: int = Field(default=60, env="TRENDING_WINDOW_MINUTES")
    trending_decay_factor: float = Field(default=0.95, env="TRENDING_DECAY_FACTOR")

    # Celery / Workers
    celery_broker_url: str = Field(
        default="amqp://guest:guest@localhost:5672//",
        env="CELERY_BROKER_URL"
    )
    celery_result_backend: str = Field(
        default="redis://localhost:6379/1",
        env="CELERY_RESULT_BACKEND"
    )
    celery_task_acks_late: bool = Field(default=True, env="CELERY_TASK_ACKS_LATE")
    celery_task_reject_on_worker_lost: bool = Field(default=True, env="CELERY_TASK_REJECT_ON_WORKER_LOST")
    celery_task_queue_max_priority: int = Field(default=10, env="CELERY_TASK_QUEUE_MAX_PRIORITY")
    celery_worker_prefetch_multiplier: int = Field(default=1, env="CELERY_WORKER_PREFETCH_MULTIPLIER")
    celery_worker_max_tasks_per_child: int = Field(default=1000, env="CELERY_WORKER_MAX_TASKS_PER_CHILD")
    celery_worker_max_memory_per_child_kb: int = Field(default=500000, env="CELERY_WORKER_MAX_MEMORY")
    celery_task_soft_time_limit: int = Field(default=300, env="CELERY_TASK_SOFT_TIME_LIMIT")
    celery_task_hard_time_limit: int = Field(default=600, env="CELERY_TASK_HARD_TIME_LIMIT")

    # Async Pipeline
    pipeline_queue_maxsize: int = Field(default=10000, env="PIPELINE_QUEUE_MAXSIZE")
    pipeline_batch_size: int = Field(default=1000, env="PIPELINE_BATCH_SIZE")
    pipeline_flush_interval: float = Field(default=1.0, env="PIPELINE_FLUSH_INTERVAL")
    pipeline_max_retries: int = Field(default=3, env="PIPELINE_MAX_RETRIES")
    pipeline_max_workers: int = Field(default=10, env="PIPELINE_MAX_WORKERS")

    # Telemetry Streaming
    telemetry_buffer_size: int = Field(default=5000, env="TELEMETRY_BUFFER_SIZE")
    telemetry_flush_interval: float = Field(default=0.5, env="TELEMETRY_FLUSH_INTERVAL")
    telemetry_max_batch_size: int = Field(default=1000, env="TELEMETRY_MAX_BATCH_SIZE")
    telemetry_retention_days: int = Field(default=90, env="TELEMETRY_RETENTION_DAYS")

    # WebSocket
    ws_max_connections: int = Field(default=10000, env="WS_MAX_CONNECTIONS")
    ws_max_queue_size: int = Field(default=500, env="WS_MAX_QUEUE_SIZE")
    ws_ping_interval: int = Field(default=25, env="WS_PING_INTERVAL")
    ws_ping_timeout: int = Field(default=10, env="WS_PING_TIMEOUT")

    # Firebase
    firebase_project_id: str = Field(default="seven963-5c2da", env="FIREBASE_PROJECT_ID")
    firebase_private_key_id: str = Field(default="", env="FIREBASE_PRIVATE_KEY_ID")
    firebase_private_key: str = Field(default="", env="FIREBASE_PRIVATE_KEY")
    firebase_client_email: str = Field(default="", env="FIREBASE_CLIENT_EMAIL")
    firebase_client_id: str = Field(default="", env="FIREBASE_CLIENT_ID")
    firebase_api_key: str = Field(default="AIzaSyBfr_wWEIwWfOasGl4KDqhqhlTXms9zsGI", env="NEXT_PUBLIC_FIREBASE_API_KEY")

    # Rate Limiting
    rate_limit_enabled: bool = Field(default=True, env="RATE_LIMIT_ENABLED")
    rate_limit_requests: int = Field(default=100, env="RATE_LIMIT_REQUESTS")
    rate_limit_window: int = Field(default=60, env="RATE_LIMIT_WINDOW")
    rate_limit_burst: int = Field(default=200, env="RATE_LIMIT_BURST")

    # Pagination
    default_page_size: int = Field(default=20, env="DEFAULT_PAGE_SIZE")
    max_page_size: int = Field(default=1000, env="MAX_PAGE_SIZE")
    cursor_based_pagination: bool = Field(default=True, env="CURSOR_BASED_PAGINATION")

    # Compression
    response_compression: CompressionEnum = Field(default=CompressionEnum.zstd, env="RESPONSE_COMPRESSION")
    compression_level: int = Field(default=3, env="COMPRESSION_LEVEL")
    compression_min_size: int = Field(default=1024, env="COMPRESSION_MIN_SIZE")

    # Cache Strategy
    cache_strategy: CacheStrategyEnum = Field(default=CacheStrategyEnum.write_through, env="CACHE_STRATEGY")
    serialization_format: SerializationFormat = Field(default=SerializationFormat.orjson, env="SERIALIZATION_FORMAT")

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False
        use_enum_values = True

    @validator("workers")
    def validate_workers(cls, v):
        cpu_count = multiprocessing.cpu_count()
        return max(1, min(v, cpu_count * 4))

    @validator("postgres_pool_size")
    def validate_pool(cls, v):
        return max(5, min(v, 200))

    @property
    def is_development(self) -> bool:
        return self.environment == EnvironmentEnum.development

    @property
    def is_production(self) -> bool:
        return self.environment == EnvironmentEnum.production

    @property
    def pickle_cache_path(self) -> str:
        path = os.path.abspath(self.pickle_cache_dir)
        os.makedirs(path, exist_ok=True)
        return path

    @property
    def vector_store_abspath(self) -> str:
        path = os.path.abspath(self.vector_store_path)
        os.makedirs(path, exist_ok=True)
        return path

    @property
    def redis_cache_config(self) -> Dict[str, Any]:
        return {
            "ttl_api": self.redis_ttl_api_cache,
            "ttl_trending": self.redis_ttl_trending,
            "ttl_recommendations": self.redis_ttl_recommendations,
            "ttl_search": self.redis_ttl_search,
            "ttl_session": self.redis_ttl_session,
        }

    @property
    def es_index_settings(self) -> Dict[str, Any]:
        return {
            "number_of_shards": self.elasticsearch_number_of_shards,
            "number_of_replicas": self.elasticsearch_number_of_replicas,
            "refresh_interval": self.elasticsearch_refresh_interval,
        }


settings = Settings()

CACHED_ENTITIES: Set[str] = {
    "vehicles", "motorcycles", "products", "tracks",
    "livestreams", "videos", "users", "projects", "news"
}

ES_INDEX_MAPPING: Dict[str, str] = {
    "vehicles": "vehicles",
    "motorcycles": "motorcycles",
    "products": "products",
    "tracks": "tracks",
    "livestreams": "livestreams",
    "videos": "videos",
    "telemetry": "telemetry",
    "users": "users",
    "projects": "projects",
    "news": "news",
}

PICKLE_CATEGORIES: List[str] = [
    "cars", "motorcycles", "tracks", "products",
    "telemetry", "ai_vectors", "trending", "recommendations"
]
