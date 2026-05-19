from common_pkg.config import Settings as CommonSettings


class Settings(CommonSettings):
    SERVICE_NAME: str = "notification-service"


settings = Settings()
