from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    APP_NAME: str = "social-graph"
    DATABASE_URL: str = "postgresql+asyncpg://user:pass@localhost:5432/social_graph"
    REDIS_URL: str = "redis://localhost:6379/0"

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


settings = Settings()
