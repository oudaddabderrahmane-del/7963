from pydantic import Field
from common_pkg.config import Settings as BaseSettings


class Settings(BaseSettings):
    SERVICE_NAME: str = Field(default="company-service")
    RIDER_SERVICE_URL: str = Field(default="http://rider-service:8003")


settings = Settings()
