"""Settings, read from COPILOT_* environment variables or a .env file.

Defaults point at a local Ollama server, so nothing costs money and no data
leaves your machine. To use a cloud provider instead, set for example:

    COPILOT_BASE_URL=https://api.openai.com/v1
    COPILOT_API_KEY=sk-...
    COPILOT_MODEL=<a model name from your provider>
    COPILOT_PRICE_IN_PER_M=<input price per million tokens>
    COPILOT_PRICE_OUT_PER_M=<output price per million tokens>
"""

from functools import lru_cache

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="COPILOT_", env_file=".env", extra="ignore"
    )

    base_url: str = "http://localhost:11434/v1"  # Ollama's OpenAI-compatible API
    api_key: SecretStr = SecretStr("ollama")  # Ollama ignores it, but it must be set
    model: str = "llama3.2:3b"
    temperature: float = Field(default=0.3, ge=0, le=2)
    max_tokens: int = Field(default=600, gt=0)
    timeout_s: float = Field(default=60.0, gt=0)
    max_retries: int = Field(default=2, ge=0)
    price_in_per_m: float = Field(default=0.0, ge=0)  # local models are free
    price_out_per_m: float = Field(default=0.0, ge=0)


@lru_cache
def get_settings() -> Settings:
    return Settings()
