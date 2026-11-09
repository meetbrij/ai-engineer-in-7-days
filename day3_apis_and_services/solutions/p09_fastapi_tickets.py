"""P09 - A Support Tickets API  [Medium]  - SOLUTION

Original problem (not from LeetCode).

Build a small FastAPI app for support tickets. create_app() must return a
NEW FastAPI app with its own empty in-memory store each time it's called
(so tests don't share data). Store tickets in a dict inside create_app.

Models (given below): TicketIn (what clients send), Ticket (what you return),
StatusUpdate (body for PATCH).

Endpoints:
  POST   /tickets            body TicketIn  -> 201, the new Ticket
                             ids are 1, 2, 3, ...; status starts as "open"
  GET    /tickets/{id}       -> 200 Ticket, or 404 {"detail": "ticket not found"}
  GET    /tickets            optional query params:
                               status: "open" | "closed"   (filter)
                               min_priority: int 1..5      (priority >= this)
                               limit: int 1..100, default 20
                             -> 200, list of Tickets ordered by id
  PATCH  /tickets/{id}       body StatusUpdate -> 200 updated Ticket, or 404

FastAPI does the validation: bad bodies or query params must give 422 without
any code from you, if the types and Query(...) constraints are declared.

Concepts: FastAPI routes, path/query/body parameters, response models,
status codes, HTTPException, an app factory, TestClient.

Run the tests:
    uv run pytest day3_apis_and_services/solutions/p09_fastapi_tickets.py
"""

from typing import Annotated, Literal

import pytest
from fastapi import FastAPI, HTTPException, Query
from fastapi.testclient import TestClient
from pydantic import BaseModel, Field


class TicketIn(BaseModel):
    title: str = Field(min_length=3, max_length=100)
    customer_email: str
    priority: int = Field(default=3, ge=1, le=5)


class Ticket(TicketIn):
    id: int
    status: Literal["open", "closed"] = "open"


class StatusUpdate(BaseModel):
    status: Literal["open", "closed"]


def create_app() -> FastAPI:
    app = FastAPI(title="Tickets")
    tickets: dict[int, Ticket] = {}

    def find(ticket_id: int) -> Ticket:
        if ticket_id not in tickets:
            raise HTTPException(status_code=404, detail="ticket not found")
        return tickets[ticket_id]

    @app.post("/tickets", status_code=201)
    def create_ticket(body: TicketIn) -> Ticket:
        ticket = Ticket(id=len(tickets) + 1, **body.model_dump())
        tickets[ticket.id] = ticket
        return ticket

    @app.get("/tickets/{ticket_id}")
    def get_ticket(ticket_id: int) -> Ticket:
        return find(ticket_id)

    @app.get("/tickets")
    def list_tickets(
        status: Literal["open", "closed"] | None = None,
        min_priority: Annotated[int | None, Query(ge=1, le=5)] = None,
        limit: Annotated[int, Query(ge=1, le=100)] = 20,
    ) -> list[Ticket]:
        result = [
            t
            for t in sorted(tickets.values(), key=lambda t: t.id)
            if (status is None or t.status == status)
            and (min_priority is None or t.priority >= min_priority)
        ]
        return result[:limit]

    @app.patch("/tickets/{ticket_id}")
    def update_status(ticket_id: int, body: StatusUpdate) -> Ticket:
        ticket = find(ticket_id).model_copy(update={"status": body.status})
        tickets[ticket_id] = ticket
        return ticket

    return app


# --- Tests: don't edit below this line ---------------------------------------


@pytest.fixture
def client():
    return TestClient(create_app())


def new(client, title="Cannot log in", priority=3, email="a@x.com"):
    return client.post(
        "/tickets", json={"title": title, "customer_email": email, "priority": priority}
    )


def test_create(client):
    r = new(client, priority=2)
    assert r.status_code == 201
    assert r.json() == {
        "title": "Cannot log in",
        "customer_email": "a@x.com",
        "priority": 2,
        "id": 1,
        "status": "open",
    }
    assert new(client).json()["id"] == 2


def test_priority_default(client):
    r = client.post(
        "/tickets", json={"title": "Refund please", "customer_email": "b@x.com"}
    )
    assert r.json()["priority"] == 3


def test_get_and_404(client):
    new(client)
    assert client.get("/tickets/1").json()["title"] == "Cannot log in"
    r = client.get("/tickets/42")
    assert r.status_code == 404
    assert r.json() == {"detail": "ticket not found"}


def test_list_and_filters(client):
    new(client, "Ticket one", priority=1)
    new(client, "Ticket two", priority=4)
    new(client, "Ticket three", priority=5)
    client.patch("/tickets/2", json={"status": "closed"})

    def titles(params):
        return [t["title"] for t in client.get("/tickets", params=params).json()]

    assert titles({}) == ["Ticket one", "Ticket two", "Ticket three"]
    assert titles({"status": "open"}) == ["Ticket one", "Ticket three"]
    assert titles({"min_priority": 4}) == ["Ticket two", "Ticket three"]
    assert titles({"status": "open", "min_priority": 4}) == ["Ticket three"]
    assert titles({"limit": 2}) == ["Ticket one", "Ticket two"]


def test_patch(client):
    new(client)
    r = client.patch("/tickets/1", json={"status": "closed"})
    assert r.status_code == 200
    assert r.json()["status"] == "closed"
    assert client.get("/tickets/1").json()["status"] == "closed"
    assert client.patch("/tickets/9", json={"status": "closed"}).status_code == 404


@pytest.mark.parametrize(
    "body",
    [
        {"title": "ab", "customer_email": "a@x.com"},
        {"title": "Valid title", "customer_email": "a@x.com", "priority": 6},
        {"customer_email": "a@x.com"},
    ],
)
def test_create_validation(client, body):
    assert client.post("/tickets", json=body).status_code == 422


@pytest.mark.parametrize(
    "params", [{"status": "pending"}, {"limit": 0}, {"limit": 101}, {"min_priority": 9}]
)
def test_list_validation(client, params):
    assert client.get("/tickets", params=params).status_code == 422


def test_patch_validation(client):
    new(client)
    assert client.patch("/tickets/1", json={"status": "archived"}).status_code == 422


def test_apps_are_independent():
    a, b = TestClient(create_app()), TestClient(create_app())
    new(a)
    assert b.get("/tickets").json() == []
