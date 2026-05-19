from pydantic import Field
from common_pkg.config import Settings as CommonSettings


class Settings(CommonSettings):
    SERVICE_NAME: str = Field(default="media-service")
    SERVICE_VERSION: str = Field(default="2.0.0")

    # Upload
    MAX_FILE_SIZE: int = Field(default=20 * 1024 * 1024 * 1024)
    MAX_SHORT_DURATION: int = Field(default=60)
    MAX_VIDEO_DURATION: int = Field(default=36000)
    CHUNK_SIZE: int = Field(default=5 * 1024 * 1024)
    UPLOAD_TEMP_DIR: str = Field(default="/tmp/uploads")

    # Transcoding
    TRANSCODE_QUEUE: str = Field(default="transcode")
    THUMBNAIL_INTERVAL: float = Field(default=5.0)
    HLS_SEGMENT_DURATION: int = Field(default=6)
    HLS_PLAYLIST_SIZE: int = Field(default=10)

    # Live
    RTMP_PORT: int = Field(default=1935)
    RTMP_HOST: str = Field(default="0.0.0.0")
    LIVE_HLS_DIR: str = Field(default="/tmp/live")
    LIVE_SEGMENT_DURATION: int = Field(default=2)
    LIVE_PLAYLIST_SIZE: int = Field(default=20)
    LIVE_DVR_MAX: int = Field(default=86400)

    # Storage
    S3_BUCKET: str = Field(default="7963-media")
    S3_REGION: str = Field(default="us-east-1")
    S3_ENDPOINT: str | None = Field(default=None)
    CDN_URL: str = Field(default="https://cdn.7963.com")
    STORAGE_BACKEND: str = Field(default="s3")

    # Moderation
    MODERATION_API_KEY: str | None = Field(default=None)
    MODERATION_MODEL: str = Field(default="default")
    AUTO_MODERATE: bool = Field(default=True)

    # Redis
    REDIS_URL: str = Field(default="redis://redis:6379/0")

    # Celery
    CELERY_BROKER_URL: str = Field(default="redis://redis:6379/1")
    CELERY_RESULT_BACKEND: str = Field(default="redis://redis:6379/2")


settings = Settings()
