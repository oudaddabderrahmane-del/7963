from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    APP_NAME: str = "vehicle-service"
    DATABASE_URL: str = "postgresql+asyncpg://user:pass@localhost:5432/vehicle_service"
    REDIS_URL: str = "redis://localhost:6379/0"
    ELASTICSEARCH_URL: str = "http://localhost:9200"
    SEED_DATA_PATH: str = "data/seed"

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


settings = Settings()
