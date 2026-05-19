from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    APP_NAME: str = "analytics-service"
    DATABASE_URL: str = "postgresql+asyncpg://user:password@localhost:5432/analytics"
    REDIS_URL: str = "redis://localhost:6379/0"
    KAFKA_BOOTSTRAP_SERVERS: str | None = None
    AGGREGATION_INTERVAL_SECONDS: int = 300
    RETENTION_DAYS: int = 90
    REALTIME_UPDATE_INTERVAL: int = 5
    VIRAL_PREDICTION_THRESHOLD: float = 0.7
    ENGINE_EMBEDDING_DIM: int = 384

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


settings = Settings()
