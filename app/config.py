"""Application configuration loaded from environment variables.

Uses Pydantic v2 settings (`pydantic-settings`) and caches the loaded settings.
"""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime configuration for the service."""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", case_sensitive=False)

    app_name: str = "Auth Service"
    environment: str = "development"

    database_url: str

    jwt_secret_key: str
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 15
    refresh_token_expire_days: int = 7

    # Comma-separated origins (kept as string to avoid JSON decoding by pydantic-settings)
    cors_origins: str = ""

    cookie_secure: bool = True
    cookie_samesite: str = "lax"


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()


def reset_settings_cache() -> None:
    """Reset cached settings (useful for tests)."""

    get_settings.cache_clear()

