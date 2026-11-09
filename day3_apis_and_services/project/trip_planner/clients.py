"""Async functions that call the upstream APIs.

Each function takes an httpx.AsyncClient (so tests can pass a fake one) and
turns every failure into UpstreamError, so callers only handle one error type.
"""

import httpx
from pydantic import BaseModel, ValidationError

from trip_planner.config import Settings
from trip_planner.models import (
    DayWeather,
    ForecastResponse,
    FxResponse,
    GeocodingResponse,
    Place,
)
from trip_planner.reference import describe_weather


class UpstreamError(Exception):
    """An upstream API failed, timed out, or sent something unexpected."""

    def __init__(self, service: str, message: str):
        super().__init__(f"{service}: {message}")
        self.service = service


# `[M: BaseModel]` makes this a generic function (Python 3.12+): whatever model
# class you pass in, you get an instance of that same class back.
async def _get[M: BaseModel](
    client: httpx.AsyncClient,
    service: str,
    url: str,
    params: dict,
    model: type[M],
    timeout: float,
) -> M:
    """GET url with params and timeout, and validate the JSON body into `model`.

    Every failure becomes UpstreamError(service, message), raised `from` the
    original exception:
      httpx.TimeoutException   -> "timed out"        (catch before RequestError!)
      httpx.HTTPStatusError    -> "HTTP <status>"    (from raise_for_status())
      httpx.RequestError       -> "request failed: <error>"
      pydantic ValidationError -> "unexpected response format"
    Tip: model.model_validate_json(response.content) parses and validates.
    """
    raise NotImplementedError


async def geocode(
    client: httpx.AsyncClient, settings: Settings, city: str
) -> Place | None:
    """Best match for a city name, or None if the API knows no such place.

    Service name "geocoding". GET settings.geocoding_url with params
    name=<city>, count=1, language="en", format="json".
    Validate into GeocodingResponse; return its first result, or None.
    """
    raise NotImplementedError


async def get_forecast(
    client: httpx.AsyncClient,
    settings: Settings,
    latitude: float,
    longitude: float,
    days: int,
) -> list[DayWeather]:
    """Daily forecast for `days` days, one DayWeather per day.

    Service name "forecast". GET settings.forecast_url with params
    latitude, longitude, timezone="auto", forecast_days=<days>, and
    daily="temperature_2m_max,temperature_2m_min,precipitation_probability_max,weather_code".
    Validate into ForecastResponse. Its `daily` holds one list per variable;
    zip them (strict=True) into DayWeather rows, with
    summary=describe_weather(weather_code).
    """
    raise NotImplementedError


async def get_exchange_rate(
    client: httpx.AsyncClient, settings: Settings, base: str, target: str
) -> float:
    """How many units of `target` one unit of `base` buys.

    Service name "exchange rates". GET settings.fx_url with params
    base=<base>, symbols=<target>. Validate into FxResponse.
    If target isn't in .rates -> UpstreamError("exchange rates", "no rate for B->T").
    """
    raise NotImplementedError
