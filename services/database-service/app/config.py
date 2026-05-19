import os


class Settings:
    SERVICE_NAME: str = os.getenv("SERVICE_NAME", "database-service")
    SERVICE_VERSION: str = os.getenv("SERVICE_VERSION", "1.0.0")
    SERVICE_PORT: int = int(os.getenv("SERVICE_PORT", "8013"))

    DATABASE_URL: str = os.getenv(
        "DATABASE_URL",
        "postgresql+asyncpg://postgres:postgres@localhost:5432/vehicle_db",
    )
    REDIS_URL: str = os.getenv("REDIS_URL", "redis://localhost:6379/0")

    R2_ACCOUNT_ID: str = os.getenv("R2_ACCOUNT_ID", "")
    R2_ACCESS_KEY: str = os.getenv("R2_ACCESS_KEY", "")
    R2_SECRET_KEY: str = os.getenv("R2_SECRET_KEY", "")
    R2_BUCKET: str = os.getenv("R2_BUCKET", "7963-vehicles")
    R2_PUBLIC_URL: str = os.getenv("R2_PUBLIC_URL", "https://cdn.7963.io/vehicles")

    ELASTICSEARCH_URL: str = os.getenv("ELASTICSEARCH_URL", "http://localhost:9200")
    ELASTICSEARCH_ENABLED: bool = os.getenv("ELASTICSEARCH_ENABLED", "false").lower() == "true"

    BATCH_SIZE: int = int(os.getenv("BATCH_SIZE", "500"))
    CACHE_TTL: int = int(os.getenv("CACHE_TTL", "300"))

    CELERY_BROKER_URL: str = os.getenv("CELERY_BROKER_URL", REDIS_URL)
    CELERY_RESULT_BACKEND: str = os.getenv("CELERY_RESULT_BACKEND", REDIS_URL)

    IMPORT_MAX_RETRIES: int = int(os.getenv("IMPORT_MAX_RETRIES", "5"))
    IMPORT_BACKOFF_FACTOR: int = int(os.getenv("IMPORT_BACKOFF_FACTOR", "2"))
    WIKIPEDIA_REQUEST_TIMEOUT: int = int(os.getenv("WIKIPEDIA_REQUEST_TIMEOUT", "30"))


settings = Settings()
