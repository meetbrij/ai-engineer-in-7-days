import pytest
from fastapi.testclient import TestClient

from trip_planner.api import app, get_http_client
from trip_planner.config import Settings, get_settings


@pytest.fixture
def settings() -> Settings:
    """Default settings, ignoring any .env file or TRIP_* variables you have."""
    return Settings(_env_file=None)


@pytest.fixture
def api(make_client, settings, routes):
    """A TestClient whose app uses the fake upstream world.

    Tests change `routes` BEFORE making a request; the override builds a fresh
    fake client from the current routes on every request.
    """
    app.dependency_overrides[get_http_client] = lambda: make_client(routes)
    app.dependency_overrides[get_settings] = lambda: settings
    yield TestClient(app)
    app.dependency_overrides.clear()


def test_health(api):
    response = api.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_trip_ok(api):
    response = api.get("/trips/Lisbon", params={"days": 3, "home": "INR"})
    assert response.status_code == 200
    body = response.json()
    assert body["city"] == "Lisbon"
    assert body["local_currency"] == "EUR"
    assert body["exchange_rate"] == pytest.approx(0.01042)
    assert [d["summary"] for d in body["days"]] == ["Mainly clear", "Rain", "Overcast"]
    assert body["days"][0]["date"] == "2026-11-10"


def test_defaults(api):
    body = api.get("/trips/Lisbon").json()
    assert body["home_currency"] == "INR"


def test_unknown_city_is_404(api, routes):
    routes["geocoding"] = {"generationtime_ms": 0.4}
    response = api.get("/trips/Atlantis")
    assert response.status_code == 404
    assert response.json() == {"detail": "city not found: Atlantis"}


def test_upstream_failure_is_502(api, routes):
    routes["forecast"] = 500
    response = api.get("/trips/Lisbon")
    assert response.status_code == 502
    assert "forecast" in response.json()["detail"]


@pytest.mark.parametrize(
    "params",
    [{"days": 0}, {"days": 17}, {"days": "three"}, {"home": "RUPEE"}, {"home": "12"}],
)
def test_bad_query_params_are_422(api, params):
    assert api.get("/trips/Lisbon", params=params).status_code == 422


def test_max_days_comes_from_settings(api, settings):
    settings.max_days = 2
    response = api.get("/trips/Lisbon", params={"days": 3})
    assert response.status_code == 422
    assert response.json()["detail"] == "days must be <= 2"


def test_settings_from_environment(monkeypatch):
    monkeypatch.setenv("TRIP_TIMEOUT_S", "2.5")
    monkeypatch.setenv("TRIP_MAX_DAYS", "5")
    s = Settings(_env_file=None)
    assert (s.timeout_s, s.max_days) == (2.5, 5)


def test_openapi_docs_exist(api):
    schema = api.get("/openapi.json").json()
    assert "/trips/{city}" in schema["paths"]
