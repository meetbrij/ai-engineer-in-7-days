"""Settings, read from REPORT_* environment variables (or a .env file)."""

from functools import lru_cache
from pathlib import Path

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

PROJECT_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="REPORT_", env_file=".env", extra="ignore"
    )

    base_url: str = "http://localhost:11434/v1"  # Ollama; any OpenAI-compatible URL
    api_key: SecretStr = SecretStr("ollama")
    model: str = "qwen3:8b"
    timeout_s: float = 120.0
    max_retries: int = 2
    max_steps: int = Field(default=8, ge=1)  # analyst LLM calls per run
    max_revisions: int = Field(default=2, ge=0)  # reviewer-requested rewrites
    data_path: Path = PROJECT_DIR / "data" / "sales.csv"
    output_dir: Path = PROJECT_DIR / "reports"


@lru_cache
def get_settings() -> Settings:
    return Settings()
