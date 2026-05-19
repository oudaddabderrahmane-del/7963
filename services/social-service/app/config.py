from pydantic import Field
from common_pkg.app.config import Settings as BaseSettings


class Settings(BaseSettings):
    SERVICE_NAME: str = Field(default="social-service")
    FEED_SERVICE_URL: str = Field(default="http://feed-service:8005")
    NOTIFICATION_SERVICE_URL: str = Field(default="http://notification-service:8009")
    AI_SERVICE_URL: str = Field(default="http://ai-service:8008")
    MEDIA_SERVICE_URL: str = Field(default="http://media-service:8007")
    LIVE_SERVICE_URL: str = Field(default="http://live-service:8010")


settings = Settings()
