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
    if local is None:
        return None, "local currency unknown for this country"
    if local == home:
        return 1.0, None
    try:
        return await get_exchange_rate(client, settings, home, local), None
    except UpstreamError as exc:
        return None, f"exchange rate unavailable ({exc})"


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
    place = await geocode(client, settings, city)
    if place is None:
        raise CityNotFoundError(city)

    home = home_currency.upper()
    local = COUNTRY_CURRENCY.get(place.country_code)

    # Both calls only need the place, so run them at the same time.
    # gather() re-raises the first error as-is (a TaskGroup would wrap it in an
    # ExceptionGroup), so a forecast failure surfaces as a plain UpstreamError.
    days_weather, (rate, warning) = await asyncio.gather(
        get_forecast(client, settings, place.latitude, place.longitude, days),
        _exchange_rate_or_warning(client, settings, home, local),
    )

    return TripPlan(
        city=place.name,
        country=place.country,
        latitude=place.latitude,
        longitude=place.longitude,
        timezone=place.timezone,
        local_currency=local,
        home_currency=home,
        exchange_rate=rate,
        days=days_weather,
        warnings=[warning] if warning else [],
    )
