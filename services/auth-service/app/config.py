from pydantic import Field
from pydantic_settings import SettingsConfigDict
from common_pkg.config import Settings as BaseSettings


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="7963_", env_file=".env", extra="ignore")

    SERVICE_NAME: str = Field(default="auth-service")
    FIREBASE_CREDENTIALS_PATH: str = Field(default="")
    GOOGLE_CLIENT_ID: str = Field(default="")


settings = Settings()
