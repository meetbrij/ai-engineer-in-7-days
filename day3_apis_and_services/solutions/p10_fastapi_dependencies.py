"""P10 - Dependencies and Error Mapping  [Medium]  - SOLUTION

Original problem (not from LeetCode).

A currency-conversion endpoint depends on an external rate provider.
Inject the provider with Depends, so tests can swap in a fake.

    GET /convert?amount=10&source=USD&target=INR
    -> 200 {"amount": 10.0, "source": "USD", "target": "INR",
            "rate": 83.0, "converted": 830.0}

Parameters (query):
  amount   float, must be > 0                       (else 422 from FastAPI)
  source   3 letters, any case: normalise to upper  (pattern ^[A-Za-z]{3}$)
  target   same rules as source

Behaviour:
  - source == target (after upper-casing) -> rate 1.0, without calling the provider
  - otherwise rate = provider.get_rate(source, target)
  - converted = round(amount * rate, 2)
  - provider raises UnknownCurrencyError -> 404, detail "unknown currency: <code>"
    (use the error's .code attribute)
  - provider raises ProviderDownError    -> 503, detail "rate provider unavailable"

Everything except the endpoint itself is written for you below:
RateProvider (the real one, which must never be called in tests), the
exceptions, the get_rate_provider dependency, and the app.

Concepts: Depends, Annotated, dependency_overrides, mapping domain errors to
HTTP status codes, query validation.

Run the tests:
    uv run pytest day3_apis_and_services/solutions/p10_fastapi_dependencies.py
"""

from typing import Annotated

import pytest
from fastapi import Depends, FastAPI, HTTPException, Query
from fastapi.testclient import TestClient


class UnknownCurrencyError(Exception):
    def __init__(self, code: str):
        super().__init__(f"unknown currency: {code}")
        self.code = code


class ProviderDownError(Exception):
    pass


class RateProvider:
    """The real provider. It would call an external API, so tests must not use it."""

    def get_rate(self, source: str, target: str) -> float:
        raise RuntimeError("the real rate provider must not be called in tests")


def get_rate_provider() -> RateProvider:
    return RateProvider()


app = FastAPI(title="Converter")

CurrencyCode = Annotated[str, Query(pattern=r"^[A-Za-z]{3}$")]


@app.get("/convert")
def convert(
    amount: Annotated[float, Query(gt=0)],
    source: CurrencyCode,
    target: CurrencyCode,
    provider: Annotated[RateProvider, Depends(get_rate_provider)],
) -> dict:
    source, target = source.upper(), target.upper()
    if source == target:
        rate = 1.0
    else:
        try:
            rate = provider.get_rate(source, target)
        except UnknownCurrencyError as exc:
            raise HTTPException(
                status_code=404, detail=f"unknown currency: {exc.code}"
            ) from exc
        except ProviderDownError as exc:
            raise HTTPException(
                status_code=503, detail="rate provider unavailable"
            ) from exc
    return {
        "amount": amount,
        "source": source,
        "target": target,
        "rate": rate,
        "converted": round(amount * rate, 2),
    }


# --- Tests: don't edit below this line ---------------------------------------


class FakeProvider:
    RATES = {("USD", "INR"): 83.0, ("EUR", "USD"): 1.085}

    def __init__(self, down: bool = False):
        self.down = down
        self.calls: list[tuple[str, str]] = []

    def get_rate(self, source: str, target: str) -> float:
        self.calls.append((source, target))
        if self.down:
            raise ProviderDownError()
        for code in (source, target):
            if code not in {"USD", "INR", "EUR"}:
                raise UnknownCurrencyError(code)
        return self.RATES[(source, target)]


@pytest.fixture
def fake():
    return FakeProvider()


@pytest.fixture
def client(fake):
    app.dependency_overrides[get_rate_provider] = lambda: fake
    yield TestClient(app)
    app.dependency_overrides.clear()


def test_convert(client, fake):
    r = client.get("/convert", params={"amount": 10, "source": "USD", "target": "INR"})
    assert r.status_code == 200
    assert r.json() == {
        "amount": 10.0,
        "source": "USD",
        "target": "INR",
        "rate": 83.0,
        "converted": 830.0,
    }
    assert fake.calls == [("USD", "INR")]


def test_codes_are_upper_cased_and_rounded(client):
    r = client.get(
        "/convert", params={"amount": 19.99, "source": "eur", "target": "usd"}
    )
    assert r.json()["source"] == "EUR"
    assert r.json()["converted"] == 21.69


def test_same_currency_skips_provider(client, fake):
    r = client.get("/convert", params={"amount": 5, "source": "inr", "target": "INR"})
    assert r.json()["rate"] == 1.0
    assert fake.calls == []


def test_unknown_currency_is_404(client):
    r = client.get("/convert", params={"amount": 5, "source": "USD", "target": "XYZ"})
    assert r.status_code == 404
    assert r.json() == {"detail": "unknown currency: XYZ"}


def test_provider_down_is_503():
    app.dependency_overrides[get_rate_provider] = lambda: FakeProvider(down=True)
    try:
        r = TestClient(app).get(
            "/convert", params={"amount": 5, "source": "USD", "target": "INR"}
        )
    finally:
        app.dependency_overrides.clear()
    assert r.status_code == 503
    assert r.json() == {"detail": "rate provider unavailable"}


@pytest.mark.parametrize(
    "params",
    [
        {"amount": 0, "source": "USD", "target": "INR"},
        {"amount": -5, "source": "USD", "target": "INR"},
        {"amount": "ten", "source": "USD", "target": "INR"},
        {"amount": 5, "source": "US", "target": "INR"},
        {"amount": 5, "source": "USD", "target": "IN1"},
        {"amount": 5, "source": "USD"},
    ],
)
def test_validation(client, params):
    assert client.get("/convert", params=params).status_code == 422
