"""Pydantic models: what the upstream APIs send us, and what we send back."""

from datetime import date

from pydantic import BaseModel, Field

# --- Upstream responses (only the fields we use; extra fields are ignored) ---


class Place(BaseModel):
    """One result from the Open-Meteo geocoding API."""

    name: str
    latitude: float
    longitude: float
    country: str
    country_code: str = Field(min_length=2, max_length=2)
    timezone: str


class GeocodingResponse(BaseModel):
    results: list[Place] = []  # the key is missing entirely when nothing matches


class DailyForecast(BaseModel):
    """Open-Meteo returns columns: one list per variable, aligned by index."""

    time: list[date]
    temperature_2m_max: list[float]
    temperature_2m_min: list[float]
    precipitation_probability_max: list[int | None]
    weather_code: list[int]


class ForecastResponse(BaseModel):
    daily: DailyForecast


class FxResponse(BaseModel):
    """Frankfurter latest-rates response."""

    base: str
    date: date
    rates: dict[str, float]


# --- Our API's response ---


class DayWeather(BaseModel):
    date: date
    max_c: float
    min_c: float
    rain_chance_pct: int | None
    summary: str


class TripPlan(BaseModel):
    city: str
    country: str
    latitude: float
    longitude: float
    timezone: str
    local_currency: str | None = None
    home_currency: str
    exchange_rate: float | None = Field(
        default=None, description="1 unit of home currency in local currency"
    )
    days: list[DayWeather]
    warnings: list[str] = []
