"""P11 - Health, Readiness and Version Endpoints  [Easy]  - SOLUTION

Original problem (not from LeetCode).

Every deployed service needs endpoints the platform can poll. Build them
with a FastAPI app factory.

    app = create_app(info, checks, check_timeout=2.0)

info: ServiceInfo(name, version, model). checks: {name: async function
returning bool} for each dependency (model endpoint, vector store...).

GET /health    -> 200 {"status": "ok"}. Liveness: checks NOTHING external.
GET /version   -> 200 {"name", "version", "model"} from info.
GET /ready     -> readiness:
  - Run all checks CONCURRENTLY (asyncio.gather), each with its own
    timeout (asyncio.wait_for or asyncio.timeout).
  - Each check's result: "ok" if it returned True, "failing" if it returned
    False or raised, "timeout" if it took longer than check_timeout.
  - 200 {"ready": true, "checks": {...}} if all are "ok", else 503 with
    "ready": false. No checks at all means ready.

Concepts: FastAPI, JSONResponse status codes, asyncio timeouts.

Run the tests:
    uv run pytest day7_production_and_cloud/solutions/p11_health_service.py
"""

import asyncio
import time
from collections.abc import Awaitable, Callable
from dataclasses import dataclass

from fastapi import FastAPI
from fastapi.responses import JSONResponse
from fastapi.testclient import TestClient


@dataclass(frozen=True)
class ServiceInfo:
    name: str
    version: str
    model: str


def create_app(
    info: ServiceInfo,
    checks: dict[str, Callable[[], Awaitable[bool]]],
    check_timeout: float = 2.0,
) -> FastAPI:
    app = FastAPI(title=info.name, version=info.version)

    async def run_check(check: Callable[[], Awaitable[bool]]) -> str:
        try:
            ok = await asyncio.wait_for(check(), timeout=check_timeout)
        except TimeoutError:
            return "timeout"
        except Exception:
            return "failing"
        return "ok" if ok else "failing"

    @app.get("/health")
    async def health() -> dict:
        return {"status": "ok"}

    @app.get("/version")
    async def version() -> dict:
        return {"name": info.name, "version": info.version, "model": info.model}

    @app.get("/ready")
    async def ready() -> JSONResponse:
        names = list(checks)
        outcomes = await asyncio.gather(*(run_check(checks[n]) for n in names))
        results = dict(zip(names, outcomes, strict=True))
        is_ready = all(r == "ok" for r in results.values())
        return JSONResponse(
            {"ready": is_ready, "checks": results}, status_code=200 if is_ready else 503
        )

    return app


# --- Tests: don't edit below this line ---------------------------------------

INFO = ServiceInfo("support-bot", "1.4.2", "qwen3:8b")


def returns(value, delay=0.0):
    async def check():
        await asyncio.sleep(delay)
        return value

    return check


async def boom():
    raise ConnectionError("unreachable")


def test_health_and_version():
    client = TestClient(create_app(INFO, {"model": boom}))
    assert client.get("/health").json() == {"status": "ok"}  # ignores dependencies
    assert client.get("/version").json() == {
        "name": "support-bot",
        "version": "1.4.2",
        "model": "qwen3:8b",
    }


def test_ready():
    client = TestClient(
        create_app(INFO, {"model": returns(True), "index": returns(True)})
    )
    response = client.get("/ready")
    assert response.status_code == 200
    assert response.json() == {"ready": True, "checks": {"model": "ok", "index": "ok"}}


def test_not_ready():
    checks = {"model": returns(False), "index": boom, "cache": returns(True)}
    response = TestClient(create_app(INFO, checks)).get("/ready")
    assert response.status_code == 503
    assert response.json() == {
        "ready": False,
        "checks": {"model": "failing", "index": "failing", "cache": "ok"},
    }


def test_timeout_and_concurrency():
    checks = {
        "slow": returns(True, delay=1.0),
        "a": returns(True, 0.2),
        "b": returns(True, 0.2),
    }
    client = TestClient(create_app(INFO, checks, check_timeout=0.3))
    start = time.perf_counter()
    response = client.get("/ready")
    elapsed = time.perf_counter() - start
    assert response.status_code == 503
    assert response.json()["checks"] == {"slow": "timeout", "a": "ok", "b": "ok"}
    assert elapsed < 0.6  # concurrent, not 0.3 + 0.2 + 0.2


def test_no_checks():
    assert TestClient(create_app(INFO, {})).get("/ready").json() == {
        "ready": True,
        "checks": {},
    }
