from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    SERVICE_NAME: str = "database-engine"
    DATABASE_URL: str = "postgresql+asyncpg://user:pass@postgres:5432/database"
    REDIS_URL: str = "redis://redis:6379/0"
    ELASTICSEARCH_URL: str = "http://elasticsearch:9200"
    PICKLE_DIR: str = "/app/data/pickle"
    IMAGE_DIR: str = "/app/data/images"
    THUMBNAIL_DIR: str = "/app/data/thumbnails"
    CACHE_TTL_SECONDS: int = 3600
    HOT_CACHE_TTL_SECONDS: int = 300
    BATCH_SIZE: int = 1000
    MAX_RETRIES: int = 3
    IMPORTER_WORKERS: int = 4
    ENABLE_ELASTICSEARCH: bool = True
    ENABLE_IMAGE_DOWNLOAD: bool = True
    ENABLE_DEDUPLICATION: bool = True
    RECOMMENDATION_CACHE_TTL: int = 600
    POPULAR_CACHE_TTL: int = 300
    TRENDING_WINDOW_HOURS: int = 24


settings = Settings()
