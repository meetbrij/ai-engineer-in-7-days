"""Fixtures for a fake upstream world built with httpx.MockTransport.

No test in this folder touches the network. A test describes how each fake
upstream API behaves through the `routes` dict, then builds a client:

    def test_something(routes, make_client):
        routes["forecast"] = 500            # the weather API is down
        client = make_client(routes)
"""

import json
from pathlib import Path

import httpx
import pytest

FIXTURES = Path(__file__).parent / "fixtures"

# (host, path) of each upstream endpoint -> the name used in `routes`
ENDPOINTS = {
    ("geocoding-api.open-meteo.com", "/v1/search"): "geocoding",
    ("api.open-meteo.com", "/v1/forecast"): "forecast",
    ("api.frankfurter.dev", "/v1/latest"): "fx",
}


def load_fixture(name: str) -> dict:
    return json.loads((FIXTURES / name).read_text(encoding="utf-8"))


@pytest.fixture
def routes() -> dict:
    """How each fake API answers. A value can be:

    - a dict:      returned as JSON with status 200
    - an int:      returned as that HTTP status with {"error": "fake error"}
    - bytes:       returned as the raw body with status 200 (e.g. broken JSON)
    - an exception instance: raised, e.g. httpx.ConnectTimeout("slow")
    """
    return {
        "geocoding": load_fixture("geocoding_lisbon.json"),
        "forecast": load_fixture("forecast_lisbon.json"),
        "fx": load_fixture("fx_inr_eur.json"),
    }


@pytest.fixture
def make_client(routes):
    """make_client(routes=None) -> httpx.AsyncClient wired to the fake APIs.

    The client records every request it sent in `client.calls`.
    """

    def factory(custom_routes: dict | None = None) -> httpx.AsyncClient:
        table = routes if custom_routes is None else custom_routes
        calls: list[httpx.Request] = []

        def handler(request: httpx.Request) -> httpx.Response:
            calls.append(request)
            name = ENDPOINTS.get((request.url.host, request.url.path))
            outcome = table.get(name, 404)
            if isinstance(outcome, Exception):
                raise outcome
            if isinstance(outcome, int):
                return httpx.Response(outcome, json={"error": "fake error"})
            if isinstance(outcome, bytes):
                return httpx.Response(200, content=outcome)
            return httpx.Response(200, json=outcome)

        client = httpx.AsyncClient(transport=httpx.MockTransport(handler))
        client.calls = calls  # type: ignore[attr-defined]
        return client

    return factory
