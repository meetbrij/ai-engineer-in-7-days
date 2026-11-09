"""The FastAPI app. Run from the project/ folder:

uv run fastapi dev trip_planner/api.py      # then open http://127.0.0.1:8000/docs
"""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Annotated

import httpx
from fastapi import Depends, FastAPI, HTTPException, Query, Request

from trip_planner.clients import UpstreamError
from trip_planner.config import Settings, get_settings
from trip_planner.models import TripPlan
from trip_planner.service import CityNotFoundError, plan_trip


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """One shared HTTP client for the app's lifetime (connection pooling)."""
    async with httpx.AsyncClient(headers={"User-Agent": "trip-planner/1.0"}) as client:
        app.state.http = client
        yield


app = FastAPI(title="Trip Planner", version="1.0.0", lifespan=lifespan)


def get_http_client(request: Request) -> httpx.AsyncClient:
    """Dependency: the shared client. Tests override this with a fake."""
    return request.app.state.http


@app.get("/health")
def health() -> dict[str, str]:
    """Liveness check: always {"status": "ok"}."""
    return {"status": "ok"}


@app.get("/trips/{city}", response_model=TripPlan)
async def get_trip(
    city: str,
    client: Annotated[httpx.AsyncClient, Depends(get_http_client)],
    settings: Annotated[Settings, Depends(get_settings)],
    days: Annotated[int, Query(ge=1, le=16, description="forecast days")] = 3,
    home: Annotated[
        str, Query(pattern=r"^[A-Za-z]{3}$", description="your currency, e.g. INR")
    ] = "INR",
) -> TripPlan:
    """Weather forecast and exchange rate for a destination city.

    - days > settings.max_days -> 422, detail "days must be <= <max_days>"
    - CityNotFoundError        -> 404, detail "city not found: <city>"
    - UpstreamError            -> 502, detail "upstream error: <error>"
    Otherwise return the TripPlan from plan_trip(...).
    """
    if days > settings.max_days:
        raise HTTPException(
            status_code=422, detail=f"days must be <= {settings.max_days}"
        )
    try:
        return await plan_trip(client, settings, city, days, home)
    except CityNotFoundError:
        raise HTTPException(status_code=404, detail=f"city not found: {city}") from None
    except UpstreamError as exc:
        raise HTTPException(status_code=502, detail=f"upstream error: {exc}") from None
