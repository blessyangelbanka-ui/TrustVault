
from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Central configuration for the TrustVault backend.

    Values are loaded from environment variables
    or the backend .env file.
    """

    APP_NAME: str = "TrustVault"
    APP_VERSION: str = "1.0.0"
    ENVIRONMENT: str = "development"

    FRONTEND_ORIGIN: str = "http://localhost:5173"

    DATABASE_URL: str = Field(
        default="",
        repr=False
    )

    SESSION_COOKIE_NAME: str = "trustvault_session"
    SESSION_EXPIRE_HOURS: int = Field(
        default=8,
        ge=1,
        le=24
    )

    MAX_UPLOAD_SIZE_MB: int = Field(
        default=10,
        ge=1,
        le=100
    )

    SECRET_KEY: str = Field(
        default="",
        repr=False
    )

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore"
    )


@lru_cache
def get_settings() -> Settings:
    """
    Create and cache one application settings instance.
    """
    return Settings()


settings = get_settings()
