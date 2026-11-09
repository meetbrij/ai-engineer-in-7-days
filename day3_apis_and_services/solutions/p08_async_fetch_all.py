"""P08 - Fetch Many URLs Concurrently  [Medium]  - SOLUTION

Original problem (not from LeetCode).

Fetch a list of URLs concurrently, but politely.

    async fetch_all(client, urls, max_concurrency=5) -> list[dict]

Return one dict per URL, in the SAME ORDER as `urls`:
  success (2xx):   {"url": url, "ok": True,  "status": <code>, "data": <parsed JSON>}
  HTTP error:      {"url": url, "ok": False, "status": <code>, "error": "HTTP <code>"}
  request failed:  {"url": url, "ok": False, "status": None,
                    "error": "<ExceptionClassName>"}   e.g. "ConnectTimeout"

Rules:
  - never have more than max_concurrency requests in flight (asyncio.Semaphore)
  - one failure must not stop the others
  - an empty list returns []

`client` is an httpx.AsyncClient. The tests give it a MockTransport whose
handler sleeps, and they count how many requests overlap.

Concepts: async/await, asyncio.gather, Semaphore, error handling per task.

Run the tests:
    uv run pytest day3_apis_and_services/solutions/p08_async_fetch_all.py
"""

import asyncio

import httpx
import pytest


async def fetch_all(
    client: httpx.AsyncClient, urls: list[str], max_concurrency: int = 5
) -> list[dict]:
    limit = asyncio.Semaphore(max_concurrency)

    async def fetch_one(url: str) -> dict:
        async with limit:  # waits here while max_concurrency calls are running
            try:
                response = await client.get(url)
            except httpx.RequestError as exc:
                return {
                    "url": url,
                    "ok": False,
                    "status": None,
                    "error": type(exc).__name__,
                }
        if response.is_success:
            return {
                "url": url,
                "ok": True,
                "status": response.status_code,
                "data": response.json(),
            }
        return {
            "url": url,
            "ok": False,
            "status": response.status_code,
            "error": f"HTTP {response.status_code}",
        }

    # gather keeps results in the same order as the coroutines passed in
    return list(await asyncio.gather(*(fetch_one(url) for url in urls)))


# --- Tests: don't edit below this line ---------------------------------------


class FakeServer:
    """Every request takes `delay` seconds; tracks the peak concurrency."""

    def __init__(self, delay: float = 0.02):
        self.delay = delay
        self.in_flight = 0
        self.peak = 0

    async def __call__(self, request: httpx.Request) -> httpx.Response:
        self.in_flight += 1
        self.peak = max(self.peak, self.in_flight)
        try:
            await asyncio.sleep(self.delay)
            path = request.url.path
            if path == "/timeout":
                raise httpx.ConnectTimeout("slow", request=request)
            if path == "/missing":
                return httpx.Response(404)
            n = int(path.strip("/"))
            return httpx.Response(200, json={"n": n, "square": n * n})
        finally:
            self.in_flight -= 1


def run(server: FakeServer, urls: list[str], **kwargs) -> list[dict]:
    async def main():
        async with httpx.AsyncClient(
            base_url="https://api.example", transport=httpx.MockTransport(server)
        ) as client:
            return await fetch_all(client, urls, **kwargs)

    return asyncio.run(main())


def test_results_in_input_order():
    urls = [f"/{n}" for n in [5, 1, 4, 2, 3]]
    results = run(FakeServer(), urls)
    assert [r["data"]["n"] for r in results] == [5, 1, 4, 2, 3]
    assert all(r["ok"] and r["status"] == 200 for r in results)
    assert results[0] == {
        "url": "/5",
        "ok": True,
        "status": 200,
        "data": {"n": 5, "square": 25},
    }


def test_respects_concurrency_limit():
    server = FakeServer()
    run(server, [f"/{n}" for n in range(12)], max_concurrency=3)
    assert server.peak == 3


def test_actually_concurrent():
    server = FakeServer()
    run(server, [f"/{n}" for n in range(5)], max_concurrency=5)
    assert server.peak == 5


def test_errors_are_captured_per_url():
    results = run(FakeServer(), ["/1", "/missing", "/timeout", "/2"])
    assert [r["ok"] for r in results] == [True, False, False, True]
    assert results[1] == {
        "url": "/missing",
        "ok": False,
        "status": 404,
        "error": "HTTP 404",
    }
    assert results[2] == {
        "url": "/timeout",
        "ok": False,
        "status": None,
        "error": "ConnectTimeout",
    }


def test_empty():
    assert run(FakeServer(), []) == []


@pytest.mark.parametrize("limit", [1, 2])
def test_small_limits(limit):
    server = FakeServer(delay=0.005)
    results = run(server, [f"/{n}" for n in range(4)], max_concurrency=limit)
    assert server.peak == limit
    assert len(results) == 4
