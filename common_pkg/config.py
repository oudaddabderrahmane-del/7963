import os
from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    SERVICE_NAME: str = Field(default="unknown-service")
    SERVICE_VERSION: str = Field(default="1.0.0")

    DATABASE_URL: str = Field(default="postgresql+asyncpg://postgres:postgres@localhost:5432/7963")
    REDIS_URL: str = Field(default="redis://localhost:6379/0")
    SECRET_KEY: str = Field(default="dev-secret-change-in-production")

    S3_BUCKET: str = Field(default="7963-media")
    S3_REGION: str = Field(default="us-east-1")
    S3_ENDPOINT: str | None = Field(default=None)
    CDN_URL: str = Field(default="https://cdn.7963.io")

    CORS_ORIGINS: list[str] = [
        "http://localhost:3000",
        "http://localhost:8000",
        "https://7963.io",
        "https://app.7963.io",
        "https://api.7963.io",
    ]

    LOG_LEVEL: str = Field(default="INFO")

    class Config:
        env_file = ".env"
        case_sensitive = True
