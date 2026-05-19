from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="7963_", env_file=".env", extra="ignore")

    SERVICE_NAME: str = Field(default="unknown")
    SERVICE_VERSION: str = Field(default="1.0.0")
    DATABASE_URL: str = Field(default="postgresql+asyncpg://postgres:postgres@localhost:5432/7963")
    REDIS_URL: str = Field(default="redis://localhost:6379/0")
    JWT_SECRET: str = Field(default="")
    JWT_ALGORITHM: str = Field(default="HS256")
    FIREBASE_PROJECT_ID: str = Field(default="")
    AWS_REGION: str = Field(default="us-east-1")
    S3_BUCKET: str = Field(default="7963-media")
    OPENSEARCH_HOST: str = Field(default="localhost:9200")
    OTEL_SERVICE_NAME: str = Field(default="")
    ELASTIC_APM_SERVER_URL: str = Field(default="")


settings = Settings()
