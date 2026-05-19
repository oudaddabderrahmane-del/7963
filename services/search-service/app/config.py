from pydantic import Field
from common_pkg.config import Settings as CommonSettings


class Settings(CommonSettings):
    SERVICE_NAME: str = Field(default="search-service")


settings = Settings()
