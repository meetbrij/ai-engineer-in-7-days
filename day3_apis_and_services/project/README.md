# Project: Trip Planner API

Build a small web service that answers one question: *"I'm going to this city
for a few days. What will the weather be, and what's the exchange rate?"*

```http
GET /trips/Lisbon?days=3&home=INR
```

```json
{
  "city": "Lisbon",
  "country": "Portugal",
  "latitude": 38.71667,
  "longitude": -9.13333,
  "timezone": "Europe/Lisbon",
  "local_currency": "EUR",
  "home_currency": "INR",
  "exchange_rate": 0.01042,
  "days": [
    {"date": "2026-11-10", "max_c": 19.4, "min_c": 12.3, "rain_chance_pct": 5, "summary": "Mainly clear"},
    ...
  ],
  "warnings": []
}
```

To answer, the service calls **three free public APIs** (no keys needed),
validates every response with Pydantic, runs independent calls concurrently,
and maps failures to the right HTTP status codes. This is the shape of most
real-world AI backends: your service orchestrates other services (later on,
LLMs, vector stores and tools).

| Upstream | Used for | Docs |
|----------|----------|------|
| Open-Meteo Geocoding | city name → coordinates, country, timezone | open-meteo.com/en/docs/geocoding-api |
| Open-Meteo Forecast | daily weather for those coordinates | open-meteo.com/en/docs |
| Frankfurter | exchange rate home → local currency | frankfurter.dev |

## The flow

```text
GET /trips/{city}
   │
   ├─ geocode(city) ─────────────► not found? → 404
   │
   ├─ at the same time (asyncio.gather):
   │     get_forecast(lat, lon, days) ──► fails? → 502 (weather is essential)
   │     exchange rate (home → local) ──► fails? → keep going, add a warning
   │
   └─ TripPlan (validated response model) → 200
```

## What you start with

```text
project/
├── conftest.py             <- makes `trip_planner` importable in tests
├── trip_planner/
│   ├── config.py           <- done: Settings via pydantic-settings (TRIP_* env vars)
│   ├── models.py           <- done: upstream response models + our TripPlan
│   ├── reference.py        <- done: country → currency, weather code → label
│   ├── clients.py          <- TODO: _get, geocode, get_forecast, get_exchange_rate
│   ├── service.py          <- TODO: _exchange_rate_or_warning, plan_trip
│   └── api.py              <- TODO: health, get_trip (the app and DI are wired up)
└── tests/                  <- 32 tests, no network needed
    ├── conftest.py         <- a fake upstream world built with httpx.MockTransport
    ├── fixtures/*.json     <- realistic upstream responses
    ├── test_clients.py
    ├── test_service.py
    └── test_api.py
```

Read `models.py` and `config.py` first: they're the contract. Then work
through the TODOs. Each stub's docstring states its rules.

## Suggested order

| Step | What | Run |
|------|------|-----|
| 1 | `clients._get`, then `geocode` | `uv run pytest day3_apis_and_services/project/tests/test_clients.py -k geocode` |
| 2 | `get_forecast`, `get_exchange_rate` | `uv run pytest day3_apis_and_services/project/tests/test_clients.py` |
| 3 | `service.py` | `uv run pytest day3_apis_and_services/project/tests/test_service.py` |
| 4 | `api.py` | `uv run pytest day3_apis_and_services/project` |

Hints:

- `_get` is where all the error handling lives: map `httpx.TimeoutException`,
  `httpx.HTTPStatusError`, `httpx.RequestError` and pydantic's
  `ValidationError` to `UpstreamError`, always with `raise ... from exc`.
  Catch `TimeoutException` **before** `RequestError`: it's a subclass.
- Open-Meteo returns the forecast as **columns** (one list per variable).
  `zip(..., strict=True)` turns them into rows.
- In the API, let FastAPI validate the query parameters (`Query(ge=..., pattern=...)`)
  and turn your own exceptions into `HTTPException`s.

## Run it for real

From the `project/` folder:

```bash
cd day3_apis_and_services/project
uv run fastapi dev trip_planner/api.py
```

Open http://127.0.0.1:8000/docs and try `/trips/{city}` with a few cities.
Override settings without touching code:

```bash
TRIP_MAX_DAYS=3 TRIP_TIMEOUT_S=5 uv run fastapi dev trip_planner/api.py
```

If a live call fails (a provider changed its URL or response format, or
you're offline), the tests still pass because they never touch the network.
Compare the live JSON with `tests/fixtures/` and update the models or settings.

## Stretch goals

- Add a **cache** for exchange rates (they change once a day): a dict with
  timestamps, or `functools.lru_cache` around a sync helper. Test it with a
  fake clock.
- Add `GET /compare?cities=Lisbon,Tokyo` that plans several trips concurrently.
- Add a retry with backoff to `_get` for 429/5xx responses (you'll write one in practice p03).
- Return a `Cache-Control` header from `/trips`.

The reference implementation is in `../solutions/project/`.
