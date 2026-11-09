"""The business logic: combine the upstream calls into one TripPlan."""

import asyncio

import httpx

from trip_planner.clients import UpstreamError, geocode, get_exchange_rate, get_forecast
from trip_planner.config import Settings
from trip_planner.models import TripPlan
from trip_planner.reference import COUNTRY_CURRENCY


class CityNotFoundError(Exception):
    """The geocoding API found no place with that name."""


async def _exchange_rate_or_warning(
    client: httpx.AsyncClient, settings: Settings, home: str, local: str | None
) -> tuple[float | None, str | None]:
    """Return (rate, None), or (None, warning). Never raises UpstreamError.

    local is None          -> (None, "local currency unknown for this country")
    local == home          -> (1.0, None), without calling the API
    API call fails         -> (None, f"exchange rate unavailable ({exc})")
    """
    raise NotImplementedError


async def plan_trip(
    client: httpx.AsyncClient,
    settings: Settings,
    city: str,
    days: int,
    home_currency: str,
) -> TripPlan:
    """Geocode the city, then fetch weather and the exchange rate concurrently.

    - unknown city                -> CityNotFoundError
    - forecast fails              -> UpstreamError (weather is essential)
    - exchange rate fails/unknown -> plan still returned, with a warning

    Steps: geocode; uppercase home_currency; look up the local currency in
    COUNTRY_CURRENCY by country_code; run get_forecast and
    _exchange_rate_or_warning concurrently with asyncio.gather; build a TripPlan
    (warnings = [warning] if there is one, else []).
    """
    raise NotImplementedError
