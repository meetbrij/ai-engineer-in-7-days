import asyncio
from datetime import date

import httpx
import pytest

from trip_planner.clients import UpstreamError, geocode, get_exchange_rate, get_forecast
from trip_planner.config import Settings
from trip_planner.reference import describe_weather


@pytest.fixture
def settings() -> Settings:
    """Default settings, ignoring any .env file or TRIP_* variables you have."""
    return Settings(_env_file=None)


def test_describe_weather():
    assert describe_weather(0) == "Clear sky"
    assert describe_weather(61) == "Rain"
    assert describe_weather(12345) == "Unknown"


def test_geocode_found(make_client, settings):
    client = make_client()
    place = asyncio.run(geocode(client, settings, "lisbon"))
    assert (place.name, place.country, place.country_code) == (
        "Lisbon",
        "Portugal",
        "PT",
    )
    assert place.latitude == pytest.approx(38.71667)
    sent = client.calls[0]
    assert sent.url.params["name"] == "lisbon"
    assert sent.url.params["count"] == "1"


def test_geocode_not_found(make_client, settings, routes):
    routes["geocoding"] = {"generationtime_ms": 0.4}  # no "results" key at all
    assert asyncio.run(geocode(make_client(routes), settings, "Atlantis")) is None


def test_forecast_rows(make_client, settings):
    client = make_client()
    days = asyncio.run(get_forecast(client, settings, 38.7, -9.1, 3))
    assert [d.date for d in days] == [
        date(2026, 11, 10),
        date(2026, 11, 11),
        date(2026, 11, 12),
    ]
    first = days[0]
    assert (first.max_c, first.min_c, first.rain_chance_pct, first.summary) == (
        19.4,
        12.3,
        5,
        "Mainly clear",
    )
    assert days[2].rain_chance_pct is None
    params = client.calls[0].url.params
    assert params["forecast_days"] == "3"
    assert "weather_code" in params["daily"]


def test_exchange_rate(make_client, settings):
    client = make_client()
    rate = asyncio.run(get_exchange_rate(client, settings, "INR", "EUR"))
    assert rate == pytest.approx(0.01042)
    params = client.calls[0].url.params
    assert (params["base"], params["symbols"]) == ("INR", "EUR")


def test_exchange_rate_missing_target(make_client, settings):
    with pytest.raises(UpstreamError, match="no rate"):
        asyncio.run(get_exchange_rate(make_client(), settings, "INR", "JPY"))


@pytest.mark.parametrize(
    ("outcome", "message"),
    [
        (500, "HTTP 500"),
        (429, "HTTP 429"),
        (httpx.ConnectTimeout("slow"), "timed out"),
        (httpx.ConnectError("refused"), "request failed"),
        (b"<html>oops</html>", "unexpected response format"),
        ({"daily": {"time": ["not a date"]}}, "unexpected response format"),
    ],
)
def test_failures_become_upstream_error(
    make_client, settings, routes, outcome, message
):
    routes["forecast"] = outcome
    with pytest.raises(UpstreamError, match=message) as info:
        asyncio.run(get_forecast(make_client(routes), settings, 0, 0, 1))
    assert info.value.service == "forecast"
    assert info.value.__cause__ is not None  # raised `from` the original error
