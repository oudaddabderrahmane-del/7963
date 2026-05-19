from common_pkg.config import Settings as CommonSettings


class Settings(CommonSettings):
    SERVICE_NAME: str = "monetization-service"


settings = Settings()
