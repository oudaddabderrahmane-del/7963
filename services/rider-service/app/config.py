from pydantic import Field
from common_pkg.config import Settings as BaseSettings


class Settings(BaseSettings):
    SERVICE_NAME: str = Field(default="rider-service")


settings = Settings()
