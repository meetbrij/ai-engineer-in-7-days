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
    try:
        response = await client.get(url, params=params, timeout=timeout)
        response.raise_for_status()
        return model.model_validate_json(response.content)
    except httpx.TimeoutException as exc:
        raise UpstreamError(service, "timed out") from exc
    except httpx.HTTPStatusError as exc:
        raise UpstreamError(service, f"HTTP {exc.response.status_code}") from exc
    except httpx.RequestError as exc:
        raise UpstreamError(service, f"request failed: {exc}") from exc
    except ValidationError as exc:
        raise UpstreamError(service, "unexpected response format") from exc


async def geocode(
    client: httpx.AsyncClient, settings: Settings, city: str
) -> Place | None:
    """Best match for a city name, or None if the API knows no such place.

    Service name "geocoding". GET settings.geocoding_url with params
    name=<city>, count=1, language="en", format="json".
    Validate into GeocodingResponse; return its first result, or None.
    """
    data = await _get(
        client,
        "geocoding",
        settings.geocoding_url,
        {"name": city, "count": 1, "language": "en", "format": "json"},
        GeocodingResponse,
        settings.timeout_s,
    )
    return data.results[0] if data.results else None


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
    data = await _get(
        client,
        "forecast",
        settings.forecast_url,
        {
            "latitude": latitude,
            "longitude": longitude,
            "daily": "temperature_2m_max,temperature_2m_min,"
            "precipitation_probability_max,weather_code",
            "timezone": "auto",
            "forecast_days": days,
        },
        ForecastResponse,
        settings.timeout_s,
    )
    d = data.daily
    return [
        DayWeather(
            date=day,
            max_c=tmax,
            min_c=tmin,
            rain_chance_pct=rain,
            summary=describe_weather(code),
        )
        for day, tmax, tmin, rain, code in zip(
            d.time,
            d.temperature_2m_max,
            d.temperature_2m_min,
            d.precipitation_probability_max,
            d.weather_code,
            strict=True,
        )
    ]


async def get_exchange_rate(
    client: httpx.AsyncClient, settings: Settings, base: str, target: str
) -> float:
    """How many units of `target` one unit of `base` buys.

    Service name "exchange rates". GET settings.fx_url with params
    base=<base>, symbols=<target>. Validate into FxResponse.
    If target isn't in .rates -> UpstreamError("exchange rates", "no rate for B->T").
    """
    data = await _get(
        client,
        "exchange rates",
        settings.fx_url,
        {"base": base, "symbols": target},
        FxResponse,
        settings.timeout_s,
    )
    if target not in data.rates:
        raise UpstreamError("exchange rates", f"no rate for {base}->{target}")
    return data.rates[target]
