import asyncio

import pytest

from trip_planner.clients import UpstreamError
from trip_planner.config import Settings
from trip_planner.service import CityNotFoundError, plan_trip


@pytest.fixture
def settings() -> Settings:
    """Default settings, ignoring any .env file or TRIP_* variables you have."""
    return Settings(_env_file=None)


def run(client, settings, city="Lisbon", days=3, home="inr"):
    return asyncio.run(plan_trip(client, settings, city, days, home))


def test_happy_path(make_client, settings):
    plan = run(make_client(), settings)
    assert (plan.city, plan.country, plan.timezone) == (
        "Lisbon",
        "Portugal",
        "Europe/Lisbon",
    )
    assert (plan.home_currency, plan.local_currency) == ("INR", "EUR")
    assert plan.exchange_rate == pytest.approx(0.01042)
    assert len(plan.days) == 3
    assert plan.warnings == []


def test_city_not_found(make_client, settings, routes):
    routes["geocoding"] = {"generationtime_ms": 0.4}
    with pytest.raises(CityNotFoundError):
        run(make_client(routes), settings, city="Atlantis")


def test_forecast_failure_is_fatal(make_client, settings, routes):
    routes["forecast"] = 503
    with pytest.raises(UpstreamError):
        run(make_client(routes), settings)


def test_fx_failure_is_only_a_warning(make_client, settings, routes):
    routes["fx"] = 500
    plan = run(make_client(routes), settings)
    assert plan.exchange_rate is None
    assert len(plan.days) == 3
    assert len(plan.warnings) == 1
    assert "exchange rate unavailable" in plan.warnings[0]


def test_same_currency_needs_no_fx_call(make_client, settings):
    client = make_client()
    plan = run(client, settings, home="EUR")
    assert plan.exchange_rate == 1.0
    assert all(req.url.host != "api.frankfurter.dev" for req in client.calls)


def test_unknown_country_currency(make_client, settings, routes):
    routes["geocoding"]["results"][0]["country_code"] = "XX"
    plan = run(make_client(routes), settings)
    assert plan.local_currency is None
    assert plan.exchange_rate is None
    assert plan.warnings == ["local currency unknown for this country"]


def test_requests_after_geocoding_use_its_coordinates(make_client, settings):
    client = make_client()
    run(client, settings)
    forecast_call = next(c for c in client.calls if c.url.host == "api.open-meteo.com")
    assert forecast_call.url.params["latitude"] == "38.71667"
