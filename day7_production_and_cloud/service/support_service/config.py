"""All configuration comes from SERVICE_* environment variables (12-factor)."""

from functools import lru_cache

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="SERVICE_", env_file=".env", extra="ignore"
    )

    name: str = "support-service"
    version: str = "1.0.0"
    base_url: str = "http://localhost:11434/v1"  # any OpenAI-compatible endpoint
    api_key: SecretStr = SecretStr("ollama")
    model: str = "llama3.2:3b"
    timeout_s: float = 60.0
    max_retries: int = 2
    max_question_chars: int = Field(default=2000, ge=1)
    requests_per_minute: int = Field(default=20, ge=1)
    daily_token_budget: int = Field(default=50_000, ge=1)
    log_level: str = "INFO"


@lru_cache
def get_settings() -> Settings:
    return Settings()
