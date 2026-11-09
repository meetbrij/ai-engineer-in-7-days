"""Settings, read from environment variables (prefix TRIP_) or a .env file."""

from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """All configuration in one validated object.

    Every field can be overridden with an environment variable named
    TRIP_<FIELD>, e.g. TRIP_TIMEOUT_S=5. A .env file in the current folder is
    read too. None of these APIs need a key; a real service would add one here
    as a SecretStr.
    """

    model_config = SettingsConfigDict(
        env_prefix="TRIP_", env_file=".env", extra="ignore"
    )

    geocoding_url: str = "https://geocoding-api.open-meteo.com/v1/search"
    forecast_url: str = "https://api.open-meteo.com/v1/forecast"
    fx_url: str = "https://api.frankfurter.dev/v1/latest"
    timeout_s: float = Field(default=10.0, gt=0)
    max_days: int = Field(default=7, ge=1, le=16)


@lru_cache
def get_settings() -> Settings:
    """Build Settings once and reuse it (also a FastAPI dependency)."""
    return Settings()
