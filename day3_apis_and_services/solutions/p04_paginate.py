"""P04 - Cursor Pagination Generator  [Easy]  - SOLUTION

Original problem (not from LeetCode).

A ticketing API lists tickets one page at a time:

    GET /tickets?limit=<n>                 first page
    GET /tickets?limit=<n>&cursor=<c>      next pages
    -> {"data": [...tickets...], "next_cursor": "<c>" or null}

Write a GENERATOR iter_tickets(client, page_size=50, max_pages=None) that
yields tickets one at a time, following next_cursor until it's null.

  - send limit=page_size on every request, and cursor only when you have one
  - stop when next_cursor is null, OR when a page has no data, OR after
    max_pages pages (if max_pages is not None)
  - fetch lazily: never request a page before the caller needs its items
  - call response.raise_for_status() on every page

Concepts: generators (yield / yield from), query params, httpx.Client,
lazy evaluation.

Run the tests:
    uv run pytest day3_apis_and_services/solutions/p04_paginate.py
"""

from collections.abc import Iterator

import httpx
import pytest


def iter_tickets(
    client: httpx.Client, page_size: int = 50, max_pages: int | None = None
) -> Iterator[dict]:
    cursor: str | None = None
    pages = 0
    while max_pages is None or pages < max_pages:
        params: dict[str, str | int] = {"limit": page_size}
        if cursor is not None:
            params["cursor"] = cursor
        response = client.get("/tickets", params=params)
        response.raise_for_status()
        page = response.json()
        pages += 1
        if not page["data"]:
            return
        yield from page["data"]
        cursor = page["next_cursor"]
        if cursor is None:
            return


# --- Tests: don't edit below this line ---------------------------------------

TICKETS = [{"id": i, "title": f"Ticket {i}"} for i in range(1, 12)]  # 11 tickets


class FakeTicketApi:
    """Serves TICKETS in pages; cursors are opaque strings like 'c5'."""

    def __init__(self, tickets=TICKETS):
        self.tickets = tickets
        self.requests: list[httpx.Request] = []

    def __call__(self, request: httpx.Request) -> httpx.Response:
        self.requests.append(request)
        if request.url.path != "/tickets":
            return httpx.Response(404)
        limit = int(request.url.params["limit"])
        start = int(request.url.params.get("cursor", "c0")[1:])
        end = start + limit
        next_cursor = f"c{end}" if end < len(self.tickets) else None
        return httpx.Response(
            200, json={"data": self.tickets[start:end], "next_cursor": next_cursor}
        )


@pytest.fixture
def api():
    return FakeTicketApi()


@pytest.fixture
def client(api):
    return httpx.Client(
        base_url="https://help.example", transport=httpx.MockTransport(api)
    )


def test_yields_everything_in_order(client, api):
    ids = [t["id"] for t in iter_tickets(client, page_size=4)]
    assert ids == list(range(1, 12))
    assert len(api.requests) == 3


def test_params_sent(client, api):
    list(iter_tickets(client, page_size=5))
    first, second = api.requests[0].url.params, api.requests[1].url.params
    assert dict(first) == {"limit": "5"}
    assert dict(second) == {"limit": "5", "cursor": "c5"}


def test_is_lazy(client, api):
    tickets = iter_tickets(client, page_size=4)
    assert api.requests == []  # nothing fetched until we ask
    next(tickets)
    assert len(api.requests) == 1


def test_max_pages(client, api):
    ids = [t["id"] for t in iter_tickets(client, page_size=3, max_pages=2)]
    assert ids == [1, 2, 3, 4, 5, 6]
    assert len(api.requests) == 2


def test_empty_api():
    api = FakeTicketApi(tickets=[])
    client = httpx.Client(
        base_url="https://help.example", transport=httpx.MockTransport(api)
    )
    assert list(iter_tickets(client)) == []


def test_http_error_raises():
    client = httpx.Client(
        base_url="https://help.example",
        transport=httpx.MockTransport(lambda r: httpx.Response(500)),
    )
    with pytest.raises(httpx.HTTPStatusError):
        list(iter_tickets(client))
