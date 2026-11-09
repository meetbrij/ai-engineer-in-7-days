"""P05 - Settings with pydantic-settings  [Easy]  - SOLUTION

Original problem (not from LeetCode).

Define AppSettings for a payments microservice using pydantic-settings.

  - environment variables use the prefix "PAY_" (PAY_API_KEY, PAY_TIMEOUT_S, ...)
  - also read a ".env" file; ignore unknown variables in it (extra="ignore")

Fields:
  api_key          SecretStr, required (no default)
  base_url         str, default "https://api.payments.example"
  timeout_s        float, default 10.0, must be > 0
  max_retries      int, default 3, between 0 and 10 inclusive
  environment      one of "dev", "staging", "prod" (a Literal); default "dev"
  allowed_origins  list[str], default empty. In an env var it's given as JSON:
                   PAY_ALLOWED_ORIGINS='["https://a.example","https://b.example"]'

And a property `is_production` -> True when environment == "prod".

Concepts: environment variables, .env files, SecretStr, Field constraints,
Literal. The tests use monkeypatch.setenv and tmp_path for .env files.

Run the tests:
    uv run pytest day3_apis_and_services/solutions/p05_settings.py
"""

from typing import Literal

import pytest
from pydantic import Field, SecretStr, ValidationError
from pydantic_settings import BaseSettings, SettingsConfigDict


class AppSettings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="PAY_", env_file=".env", extra="ignore"
    )

    api_key: SecretStr
    base_url: str = "https://api.payments.example"
    timeout_s: float = Field(default=10.0, gt=0)
    max_retries: int = Field(default=3, ge=0, le=10)
    environment: Literal["dev", "staging", "prod"] = "dev"
    allowed_origins: list[str] = []

    @property
    def is_production(self) -> bool:
        return self.environment == "prod"


# --- Tests: don't edit below this line ---------------------------------------


@pytest.fixture(autouse=True)
def clean_env(monkeypatch, tmp_path):
    """Start every test with no PAY_* variables and an empty working folder."""
    import os

    for key in list(os.environ):
        if key.upper().startswith("PAY_"):
            monkeypatch.delenv(key)
    monkeypatch.chdir(tmp_path)  # so a stray .env elsewhere can't leak in


def test_defaults(monkeypatch):
    monkeypatch.setenv("PAY_API_KEY", "sk-test")
    s = AppSettings()
    assert s.base_url == "https://api.payments.example"
    assert (s.timeout_s, s.max_retries, s.environment) == (10.0, 3, "dev")
    assert s.allowed_origins == []
    assert s.is_production is False


def test_api_key_is_required():
    with pytest.raises(ValidationError) as info:
        AppSettings()
    assert info.value.errors()[0]["loc"] == ("api_key",)


def test_secret_is_masked(monkeypatch):
    monkeypatch.setenv("PAY_API_KEY", "sk-live-very-secret")
    s = AppSettings()
    assert isinstance(s.api_key, SecretStr)
    assert "very-secret" not in repr(s)
    assert "very-secret" not in str(s.api_key)
    assert s.api_key.get_secret_value() == "sk-live-very-secret"


def test_values_from_env_are_converted(monkeypatch):
    monkeypatch.setenv("PAY_API_KEY", "k")
    monkeypatch.setenv("PAY_TIMEOUT_S", "2.5")
    monkeypatch.setenv("PAY_MAX_RETRIES", "0")
    monkeypatch.setenv("PAY_ENVIRONMENT", "prod")
    monkeypatch.setenv(
        "PAY_ALLOWED_ORIGINS", '["https://a.example","https://b.example"]'
    )
    s = AppSettings()
    assert (s.timeout_s, s.max_retries) == (2.5, 0)
    assert s.is_production is True
    assert s.allowed_origins == ["https://a.example", "https://b.example"]


@pytest.mark.parametrize(
    ("name", "value"),
    [("PAY_TIMEOUT_S", "0"), ("PAY_MAX_RETRIES", "11"), ("PAY_ENVIRONMENT", "qa")],
)
def test_invalid_values(monkeypatch, name, value):
    monkeypatch.setenv("PAY_API_KEY", "k")
    monkeypatch.setenv(name, value)
    with pytest.raises(ValidationError):
        AppSettings()


def test_reads_dotenv_and_env_wins(monkeypatch, tmp_path):
    (tmp_path / ".env").write_text(
        "PAY_API_KEY=from-dotenv\nPAY_TIMEOUT_S=4\nUNRELATED=1\n", encoding="utf-8"
    )
    s = AppSettings()
    assert s.api_key.get_secret_value() == "from-dotenv"
    assert s.timeout_s == 4.0
    monkeypatch.setenv("PAY_TIMEOUT_S", "9")
    assert AppSettings().timeout_s == 9.0  # a real env var beats .env
