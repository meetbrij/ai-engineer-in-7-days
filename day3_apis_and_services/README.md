# Day 3 — APIs & Services

Almost everything an AI engineer builds is a service that talks to other
services. An LLM is an HTTP API, a vector database is an HTTP API, and the
agent tools you'll write call HTTP APIs. Today you learn to **call** APIs
reliably, **validate** what comes back, do it **concurrently**, keep secrets
**out of your code**, and **serve** your own API with FastAPI.

## How to use this page

Same as before:

> **Try it**: paste into `playground/scratch.py`, predict, run
> `uv run playground/scratch.py`, check the *Output* fold.

> **Practice**: implement the file in `practice/`, run its tests until green.
> Answers are in `solutions/`.

Most snippets here use a **fake server** (`httpx.MockTransport`, explained in
section 3) so they run offline and always print the same thing. A few
*Try it live* boxes call real public APIs. Their output depends on the day.

The day ends with the **Trip Planner API** project (section 9).

## Contents

1. [Setup](#1-setup)
2. [HTTP in 15 minutes](#2-http-in-15-minutes)
3. [Calling APIs with httpx](#3-calling-apis-with-httpx)
4. [Reliable clients: timeouts, retries, pagination](#4-reliable-clients-timeouts-retries-pagination)
5. [Secrets and configuration](#5-secrets-and-configuration)
6. [Pydantic: validating data at the edges](#6-pydantic-validating-data-at-the-edges)
7. [Async Python](#7-async-python)
8. [FastAPI: serving your own API](#8-fastapi-serving-your-own-api)
9. [Project: Trip Planner API](#9-project-trip-planner-api)
10. [Day 3 checklist](#10-day-3-checklist)

---

## 1. Setup

Day 3's libraries are already in `pyproject.toml`:

```bash
uv sync
```

| Package | What it's for |
|---------|---------------|
| `httpx` | HTTP client, sync and async (the modern `requests`) |
| `pydantic` | data validation with type hints |
| `pydantic-settings` | configuration from environment variables and `.env` files |
| `fastapi[standard]` | web framework, plus `uvicorn` (the server) and the `fastapi` CLI |

---

## 2. HTTP in 15 minutes

An HTTP exchange is one **request** and one **response**, both plain text
with a start line, headers, and an optional body.

```http
GET /v1/forecast?latitude=19.07&longitude=72.88 HTTP/1.1
Host: api.open-meteo.com
Accept: application/json
User-Agent: trip-planner/1.0
```

```http
HTTP/1.1 200 OK
Content-Type: application/json
Cache-Control: max-age=900

{"latitude": 19.07, "longitude": 72.88, "daily": {...}}
```

### Methods

| Method | Meaning | Body? | Safe to retry? |
|--------|---------|-------|----------------|
| `GET` | read a resource | no | yes |
| `POST` | create / trigger an action | yes | **no** (may create twice) |
| `PUT` | replace a resource | yes | yes (idempotent) |
| `PATCH` | change part of a resource | yes | depends |
| `DELETE` | remove a resource | rarely | yes (idempotent) |

**Idempotent** means doing it twice has the same effect as doing it once.
That decides whether automatic retries are safe. Payment and order APIs
solve the POST problem with an **idempotency key** header: send the same key
on a retry and the server won't create a second charge.

### Status codes

| Range | Meaning | The ones you'll meet |
|-------|---------|----------------------|
| 2xx | success | `200 OK`, `201 Created`, `204 No Content` |
| 3xx | redirect | `301`, `302`, `304 Not Modified` |
| 4xx | **your** request is wrong; retrying won't help... | `400`, `401 Unauthorized` (who are you?), `403 Forbidden` (not allowed), `404`, `409 Conflict`, `422 Unprocessable` (validation) |
| | ...except | `408 Timeout`, `429 Too Many Requests` (slow down, then retry) |
| 5xx | **their** side failed; often worth a retry | `500`, `502 Bad Gateway`, `503 Unavailable`, `504 Gateway Timeout` |

### Headers you'll use

| Header | Purpose |
|--------|---------|
| `Content-Type: application/json` | what format the body is in |
| `Accept: application/json` | what format you want back |
| `Authorization: Bearer <token>` | OAuth / JWT tokens, and most LLM APIs |
| `X-API-Key: <key>` (or similar) | simple API-key auth; the exact header name varies by provider |
| `Retry-After: 30` | sent with 429/503: wait this many seconds (or until a date) |
| `User-Agent` | who's calling; some APIs reject requests without one |

### Parameters and bodies

- **Path parameters** identify a resource: `/orders/42`.
- **Query parameters** filter or shape it: `/orders?status=open&limit=20`.
  Special characters must be URL-encoded (`&` becomes `%26`, a space becomes `%20` or `+`).
  Let the library do it.
- **JSON body** for POST/PUT/PATCH: `{"sku": "MUG", "qty": 2}`.

### REST in one paragraph

A REST API models **resources** as nouns in URLs (`/customers/7/orders`) and
uses **methods** as verbs. Collections support `GET` (list) and `POST`
(create); items support `GET`, `PUT`/`PATCH` and `DELETE`. List endpoints are
**paginated**. Errors come back as JSON with a 4xx/5xx status.

### Try it from the terminal

`curl` is the universal HTTP tool. It's worth knowing for debugging:

```bash
curl -s "https://api.frankfurter.dev/v1/latest?base=USD&symbols=INR,EUR"
curl -s -i "https://api.frankfurter.dev/v1/latest?base=USD&symbols=INR"   # -i shows headers
curl -s -X POST https://httpbin.org/post -H "Content-Type: application/json" -d '{"qty": 2}'
```

(Bruno and Postman do the same with a GUI.)

---

## 3. Calling APIs with httpx

`httpx` feels like JavaScript's `fetch`, with two differences: it has a
**sync** and an **async** API, and it raises exceptions for network failures
(non-2xx responses don't raise until you ask).

```python
import httpx

r = httpx.get("https://api.frankfurter.dev/v1/latest", params={"base": "USD"}, timeout=10)
r.raise_for_status()  # raise if 4xx/5xx
data = r.json()
```

For more than one call, use a **`Client`**. It reuses connections (much
faster), and holds shared settings such as `base_url`, headers and timeout. Use it
as a context manager so connections get closed.

### A fake server for learning and testing

`httpx.MockTransport(handler)` replaces the network with a Python function:
it receives the `httpx.Request` and returns an `httpx.Response`. Your code
can't tell the difference. That's how you'll test every API client this week,
and why these snippets run offline.

> **Try it**

```python
import httpx


def fake_shop(request: httpx.Request) -> httpx.Response:
    """A tiny fake server: inspect the request, return a response."""
    if request.url.path == "/v1/products/42":
        return httpx.Response(200, json={"id": 42, "name": "Mug", "price": 9.5})
    return httpx.Response(404, json={"error": "not found"})


client = httpx.Client(
    base_url="https://shop.example",
    transport=httpx.MockTransport(fake_shop),  # remove this line to use the network
    timeout=10.0,
)

r = client.get("/v1/products/42", params={"currency": "INR", "fields": "name,price"})
print(r.status_code, r.headers["content-type"])
print(r.url)  # params are URL-encoded for you
product = r.json()
print(product["name"], product["price"])

r = client.get("/v1/products/999")
print(r.status_code, r.is_success, r.json())
try:
    r.raise_for_status()
except httpx.HTTPStatusError as exc:
    print("HTTPStatusError:", exc.response.status_code, exc.request.url.path)
client.close()
```

<details><summary>Output</summary>

```text
200 application/json
https://shop.example/v1/products/42?currency=INR&fields=name%2Cprice
Mug 9.5
404 False {'error': 'not found'}
HTTPStatusError: 404 /v1/products/999
```
</details>

### Sending data and auth headers

> **Try it**

```python
import json

import httpx


def echo(request: httpx.Request) -> httpx.Response:
    """Fake server that reports back what it received."""
    return httpx.Response(
        201,
        json={
            "method": request.method,
            "auth": request.headers.get("authorization"),
            "content_type": request.headers.get("content-type"),
            "body": json.loads(request.content),
        },
    )


headers = {"Authorization": "Bearer sk-test-123"}  # in real code: from settings
with httpx.Client(transport=httpx.MockTransport(echo), headers=headers) as client:
    r = client.post("https://api.example/orders", json={"sku": "MUG", "qty": 2})
    print(r.status_code)
    print(r.json())
```

<details><summary>Output</summary>

```text
201
{'method': 'POST', 'auth': 'Bearer sk-test-123', 'content_type': 'application/json', 'body': {'sku': 'MUG', 'qty': 2}}
```

`json=` serialises the dict and sets `Content-Type` for you. Use `data=` for
form fields and `content=` for raw bytes.
</details>

### What can go wrong

```text
httpx.HTTPError
├── httpx.HTTPStatusError        the server answered 4xx/5xx (only from raise_for_status())
└── httpx.RequestError           no usable answer at all
    └── httpx.TransportError
        ├── httpx.TimeoutException       ConnectTimeout, ReadTimeout, WriteTimeout, PoolTimeout
        ├── httpx.NetworkError           ConnectError, ReadError, ...
        └── ...
```

- **Always set a timeout.** httpx defaults to 5 seconds; choose deliberately:
  `timeout=httpx.Timeout(10.0, connect=3.0)`. A call with no timeout can hang a
  worker forever.
- Catch **specific** errors, and catch `TimeoutException` before `RequestError`
  (it's a subclass).
- Bad JSON raises `json.JSONDecodeError` (a `ValueError`) from `r.json()`.

> **Try it**

```python
import httpx


def slow(request: httpx.Request) -> httpx.Response:
    raise httpx.ConnectTimeout("connect timed out", request=request)


def broken(request: httpx.Request) -> httpx.Response:
    return httpx.Response(200, content=b"<html>Service down</html>")


for handler in (slow, broken):
    client = httpx.Client(transport=httpx.MockTransport(handler))
    try:
        print(client.get("https://api.example/data").json())
    except httpx.TimeoutException as exc:
        print("timeout:", type(exc).__name__)
    except httpx.RequestError as exc:
        print("network problem:", exc)
    except ValueError:
        print("got a response, but it wasn't JSON")
```

<details><summary>Output</summary>

```text
timeout: ConnectTimeout
got a response, but it wasn't JSON
```
</details>

> **Try it live** (needs internet; the output changes daily)
>
> ```python
> import httpx
>
> r = httpx.get(
>     "https://api.frankfurter.dev/v1/latest",
>     params={"base": "USD", "symbols": "INR,EUR"},
>     timeout=10,
> )
> print(r.status_code, r.json())
> ```

> **Practice**
>
> - `p01_retry_after.py`: parse the `Retry-After` header (seconds or an HTTP date)
> - `p02_get_json.py`: a `get_json` helper that turns every failure into one
>   clear `ApiError`. Tested with `MockTransport`.

---

## 4. Reliable clients: timeouts, retries, pagination

Networks fail. Good clients expect it.

### Retries with exponential backoff

Retry only what **can** succeed on a second try:

| Retry | Don't retry |
|-------|-------------|
| connection errors, timeouts | 400, 401, 403, 404, 422 (your request is wrong) |
| 429 (honour `Retry-After`) | non-idempotent POSTs without an idempotency key |
| 500, 502, 503, 504 | |

Wait longer after each failure (**exponential backoff**: 0.5s, 1s, 2s, 4s...),
cap the wait, and limit the attempts. In production add **jitter**: a random
spread such as `delay * random.uniform(0.5, 1.5)`, so a thousand clients don't
all retry at the same instant.

> **Try it**

```python
import time

import httpx

calls = {"n": 0}


def flaky(request: httpx.Request) -> httpx.Response:
    calls["n"] += 1
    if calls["n"] < 3:  # fail twice, then recover
        return httpx.Response(503, json={"error": "busy"})
    return httpx.Response(200, json={"report": "ready"})


client = httpx.Client(transport=httpx.MockTransport(flaky))
RETRYABLE = {429, 500, 502, 503, 504}


def get_with_retry(url: str, max_attempts: int = 4, base_delay: float = 0.1) -> dict:
    for attempt in range(1, max_attempts + 1):
        try:
            r = client.get(url)
            if r.status_code not in RETRYABLE:
                r.raise_for_status()  # a 404 etc. fails immediately
                return r.json()
            problem = f"HTTP {r.status_code}"
        except httpx.TransportError as exc:
            problem = type(exc).__name__
        print(f"attempt {attempt}: {problem}")
        if attempt == max_attempts:
            raise RuntimeError(f"gave up after {max_attempts} attempts: {problem}")
        delay = base_delay * 2 ** (attempt - 1)  # 0.1, 0.2, 0.4 ...
        print(f"  retrying in {delay:.1f}s")
        time.sleep(delay)
    raise AssertionError("unreachable")


print(get_with_retry("https://api.example/report"))
```

<details><summary>Output</summary>

```text
attempt 1: HTTP 503
  retrying in 0.1s
attempt 2: HTTP 503
  retrying in 0.2s
{'report': 'ready'}
```
</details>

Libraries such as `tenacity` package this pattern as a decorator. Write it
once by hand (practice p03) so you know what they do.

### Pagination

APIs return big lists one page at a time. Common styles:

| Style | Request | Response tells you |
|-------|---------|--------------------|
| page number | `?page=3&per_page=50` | total pages, or an empty page at the end |
| offset | `?offset=100&limit=50` | total count |
| **cursor** | `?cursor=abc123` | `next_cursor` (null on the last page) |
| Link header | follow `Link: <...>; rel="next"` | the next URL |

Cursor pagination is the most robust: it doesn't skip or repeat items while
data changes. Wrap any style in a **generator**, and callers just loop:

> **Try it**

```python
import httpx

ORDERS = [f"order-{i}" for i in range(1, 8)]


def paged_api(request: httpx.Request) -> httpx.Response:
    start = int(request.url.params.get("cursor", 0))
    limit = int(request.url.params["limit"])
    end = start + limit
    return httpx.Response(
        200,
        json={"items": ORDERS[start:end], "next_cursor": end if end < len(ORDERS) else None},
    )


client = httpx.Client(transport=httpx.MockTransport(paged_api))


def iter_orders(page_size: int = 3):
    params = {"limit": page_size}
    while True:
        page = client.get("https://api.example/orders", params=params).json()
        print(f"  (fetched a page of {len(page['items'])})")
        yield from page["items"]  # hand items out one by one
        if page["next_cursor"] is None:
            return
        params["cursor"] = page["next_cursor"]


print(list(iter_orders()))
first = next(iter_orders())  # lazy: only one page is fetched
print(first)
```

<details><summary>Output</summary>

```text
  (fetched a page of 3)
  (fetched a page of 3)
  (fetched a page of 1)
['order-1', 'order-2', 'order-3', 'order-4', 'order-5', 'order-6', 'order-7']
  (fetched a page of 3)
order-1
```
</details>

> **Practice**
>
> - `p03_retry_with_backoff.py`: a reusable retry helper with backoff, a cap
>   and `Retry-After`. Tested with a fake `sleep`, so no real waiting.
> - `p04_paginate.py`: a cursor-pagination generator over a fake API

---

## 5. Secrets and configuration

API keys, database passwords and tokens are **secrets**. The rules:

1. **Never** put them in code, notebooks, commit history, screenshots, chat
   messages or logs. A key pushed to a public GitHub repo is usually found by
   scanners within minutes.
2. Read them from **environment variables**. In development, keep them in a
   `.env` file that's **git-ignored** (ours is: check `.gitignore`).
3. Commit a `.env.example` with the variable **names** and dummy values, so
   others know what to set.
4. In production, use the platform's secret store (AWS Secrets Manager,
   Azure Key Vault, GitHub Actions secrets...), which injects env vars.
5. If a secret leaks: **rotate it** (revoke and issue a new one). Deleting the
   commit isn't enough.

```bash
# .env  (git-ignored, never committed)
SHOP_API_KEY=sk-live-real-key-here
SHOP_TIMEOUT_S=5

# .env.example  (committed)
SHOP_API_KEY=replace-me
SHOP_TIMEOUT_S=10
```

`os.environ["SHOP_API_KEY"]` works, but everything arrives as a string with
no validation. **pydantic-settings** gives you one typed, validated settings
object, read from env vars and `.env`:

> **Try it**

```python
import os

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

os.environ["SHOP_API_KEY"] = "sk-live-abc123"  # normally set outside the code
os.environ["SHOP_TIMEOUT_S"] = "2.5"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="SHOP_", env_file=".env", extra="ignore")

    api_key: SecretStr  # required: startup fails loudly if missing
    base_url: str = "https://api.shop.example"
    timeout_s: float = Field(default=10.0, gt=0)
    debug: bool = False


settings = Settings()
print(settings.base_url, settings.timeout_s, type(settings.timeout_s).__name__)
print(settings.api_key)  # masked, so it's safe in logs and tracebacks
print(repr(settings))
print(settings.api_key.get_secret_value()[:7] + "...")  # explicit opt-in to read it
```

<details><summary>Output</summary>

```text
https://api.shop.example 2.5 float
**********
Settings(api_key=SecretStr('**********'), base_url='https://api.shop.example', timeout_s=2.5, debug=False)
sk-live...
```
</details>

Env var names are matched case-insensitively and get the prefix:
`SHOP_TIMEOUT_S` → `timeout_s`. Strings are converted to the declared types
(`"2.5"` → `2.5`, `"true"` → `True`). Real env vars win over `.env` values.

> **Practice**
>
> - `p05_settings.py`: a settings class with a secret, defaults, validation and a `.env` file

---

## 6. Pydantic: validating data at the edges

Data that crosses a boundary (an API response, a request body, a config file, an
**LLM's output**) can't be trusted. Pydantic turns type hints into a
validator: declare the shape once, and every incoming dict is checked and
converted, or rejected with precise errors.

| | dataclass (Day 1) | Pydantic `BaseModel` |
|---|---|---|
| Checks types at runtime | no | **yes** |
| Converts `"2"` → `2`, `"2026-03-05"` → `date` | no | yes |
| Constraints (`ge`, `max_length`, regex...) | no | yes |
| JSON in/out, JSON Schema | manual | built in |
| Use for | internal data you create | data **from outside** |

### Models, types and constraints

> **Try it**

```python
from datetime import date
from typing import Literal

from pydantic import BaseModel, Field, ValidationError, field_validator


class Item(BaseModel):
    sku: str
    qty: int = Field(ge=1)  # >= 1
    price: float = Field(gt=0)


class Order(BaseModel):
    order_id: str
    placed_on: date
    status: Literal["pending", "paid", "shipped"] = "pending"  # one of these values
    email: str
    items: list[Item] = Field(min_length=1)  # nested models, at least one
    note: str | None = None  # optional

    @field_validator("email")
    @classmethod
    def normalise_email(cls, value: str) -> str:
        value = value.strip().lower()
        if "@" not in value:
            raise ValueError("not an email address")
        return value


raw = {
    "order_id": "O-1",
    "placed_on": "2026-03-05",  # string -> date
    "email": " Asha@Shop.COM ",
    "items": [{"sku": "MUG", "qty": "2", "price": 9.5}],  # "2" -> 2
}
order = Order.model_validate(raw)
print(order.placed_on, type(order.placed_on).__name__, order.items[0].qty, order.email)
print(order.status, order.note)
print(order.model_dump())
print(order.model_dump_json(exclude_none=True))

try:
    Order.model_validate(
        {
            "order_id": "O-2",
            "placed_on": "yesterday",
            "email": "nope",
            "status": "lost",
            "items": [{"sku": "A", "qty": 0, "price": 1}],
        }
    )
except ValidationError as exc:
    print(exc.error_count(), "errors")
    for err in exc.errors():
        print(" ", ".".join(str(part) for part in err["loc"]), "->", err["msg"])
```

<details><summary>Output</summary>

```text
2026-03-05 date 2 asha@shop.com
pending None
{'order_id': 'O-1', 'placed_on': datetime.date(2026, 3, 5), 'status': 'pending', 'email': 'asha@shop.com', 'items': [{'sku': 'MUG', 'qty': 2, 'price': 9.5}], 'note': None}
{"order_id":"O-1","placed_on":"2026-03-05","status":"pending","email":"asha@shop.com","items":[{"sku":"MUG","qty":2,"price":9.5}]}
4 errors
  placed_on -> Input should be a valid date or datetime, input is too short
  status -> Input should be 'pending', 'paid' or 'shipped'
  email -> Value error, not an email address
  items.0.qty -> Input should be greater than or equal to 1
```

Every problem is reported at once, with a path (`items.0.qty`) to the exact
field: the "collect all errors" pattern from Day 2, for free.
</details>

The key methods:

| Method | Does |
|--------|------|
| `Model.model_validate(dict)` | dict → model (validates) |
| `Model.model_validate_json(text_or_bytes)` | JSON → model in one fast step |
| `m.model_dump()` / `m.model_dump(mode="json")` | model → dict (Python types / JSON-safe types) |
| `m.model_dump_json()` | model → JSON string |
| `m.model_copy(update={...})` | a changed copy |
| `Model.model_json_schema()` | JSON Schema describing the model |

Pydantic's default **lax** mode converts sensible strings (`"2"` → `2`).
Use `Field(strict=True)` or `model_config = ConfigDict(strict=True)` when you
want exact types only.

### camelCase APIs, extra fields and computed values

> **Try it**

```python
from pydantic import BaseModel, ConfigDict, computed_field
from pydantic.alias_generators import to_camel


class LineItem(BaseModel):
    # Accept camelCase keys from the API; keep snake_case in Python.
    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True)

    product_name: str
    unit_price: float
    quantity: int

    @computed_field  # included in dumps, computed from other fields
    @property
    def line_total(self) -> float:
        return round(self.unit_price * self.quantity, 2)


payload = '{"productName": "Desk Lamp", "unitPrice": 34.0, "quantity": 2, "internalFlag": true}'
item = LineItem.model_validate_json(payload)
print(item.product_name, item.line_total)
print(item.model_dump())  # snake_case; the unknown internalFlag was ignored
print(item.model_dump(by_alias=True))  # camelCase, for sending back to the API
```

<details><summary>Output</summary>

```text
Desk Lamp 68.0
{'product_name': 'Desk Lamp', 'unit_price': 34.0, 'quantity': 2, 'line_total': 68.0}
{'productName': 'Desk Lamp', 'unitPrice': 34.0, 'quantity': 2, 'lineTotal': 68.0}
```
</details>

Unknown fields are **ignored** by default. That's the right choice for API
responses, because providers add fields all the time. Use
`ConfigDict(extra="forbid")` for **your** inputs, where an unknown field is
probably a typo.

### JSON Schema: the bridge to LLMs

Every model can describe itself as JSON Schema. On Day 4 you'll hand schemas
like this to an LLM ("answer in exactly this shape") and validate its reply
with the same model:

> **Try it**

```python
import json
from typing import Literal

from pydantic import BaseModel, Field


class TicketTriage(BaseModel):
    """How to route a customer support ticket."""

    category: Literal["billing", "bug", "account", "other"]
    priority: int = Field(ge=1, le=5, description="1 = most urgent")
    summary: str = Field(max_length=120)


print(json.dumps(TicketTriage.model_json_schema(), indent=2))
```

<details><summary>Output</summary>

```text
{
  "description": "How to route a customer support ticket.",
  "properties": {
    "category": {
      "enum": [
        "billing",
        "bug",
        "account",
        "other"
      ],
      "title": "Category",
      "type": "string"
    },
    "priority": {
      "description": "1 = most urgent",
      "maximum": 5,
      "minimum": 1,
      "title": "Priority",
      "type": "integer"
    },
    "summary": {
      "maxLength": 120,
      "title": "Summary",
      "type": "string"
    }
  },
  "required": [
    "category",
    "priority",
    "summary"
  ],
  "title": "TicketTriage",
  "type": "object"
}
```
</details>

For a bare list of models, use a `TypeAdapter`:
`TypeAdapter(list[Item]).validate_python(rows)`.

> **Practice**
>
> - `p06_order_model.py`: model a camelCase order API (aliases, nesting,
>   constraints, a validator, a computed total)
> - `p07_parse_llm_json.py`: pull JSON out of a chatty LLM reply and validate it

---

## 7. Async Python

When a program waits on the network, the CPU sits idle. **Async** lets one
thread start many waits at once and get on with other work while they're in
flight. It's the same idea as JavaScript's event loop and Promises:

| JavaScript | Python |
|------------|--------|
| `async function f() {}` | `async def f():` |
| `await fetch(url)` | `await client.get(url)` |
| `Promise.all([...])` | `await asyncio.gather(...)` |
| the event loop is always running | start it once: `asyncio.run(main())` |
| `setTimeout` / `sleep` promise | `await asyncio.sleep(seconds)` |

Calling an `async def` function doesn't run it. It returns a **coroutine**,
which runs only when awaited (or scheduled as a task).

> **Try it**

```python
import asyncio
import time


async def fetch(name: str, seconds: float) -> str:
    print(f"start {name}")
    await asyncio.sleep(seconds)  # stands in for a network call
    print(f"done  {name}")
    return f"{name} ({seconds}s)"


async def main() -> None:
    t0 = time.perf_counter()
    await fetch("weather", 0.3)
    await fetch("rates", 0.2)
    print(f"one after another: {time.perf_counter() - t0:.1f}s")

    t0 = time.perf_counter()
    results = await asyncio.gather(
        fetch("weather", 0.3), fetch("rates", 0.2), fetch("news", 0.1)
    )
    print(results)  # results come back in the order you passed them
    print(f"concurrently: {time.perf_counter() - t0:.1f}s")


asyncio.run(main())
```

<details><summary>Output</summary>

```text
start weather
done  weather
start rates
done  rates
one after another: 0.5s
start weather
start rates
start news
done  news
done  rates
done  weather
['weather (0.3s)', 'rates (0.2s)', 'news (0.1s)']
concurrently: 0.3s
```
</details>

### When async helps, and when it hurts

- **Helps:** many concurrent I/O waits, such as calling several APIs, LLMs or databases,
  or serving many web requests.
- **Doesn't help:** CPU-heavy work (parsing, maths, embeddings computed
  locally). That needs processes or native libraries.
- **Hurts:** a blocking call inside async code. `time.sleep(1)`,
  `requests.get(...)` or a slow loop stops the **whole** event loop and every
  other request with it. Use async libraries (`httpx.AsyncClient`) and
  `await asyncio.sleep`.

### Errors, limits and timeouts

> **Try it**

```python
import asyncio


async def call(i: int) -> int:
    await asyncio.sleep(0.01 * i)
    if i == 3:
        raise ValueError(f"item {i} failed")
    return i * 10


async def main() -> None:
    # 1. return_exceptions=True: one failure doesn't lose the other results
    print(await asyncio.gather(*(call(i) for i in range(1, 5)), return_exceptions=True))

    # 2. a Semaphore caps concurrency: never more than 2 calls in flight
    limit = asyncio.Semaphore(2)
    running = peak = 0

    async def limited(i: int) -> int:
        nonlocal running, peak
        async with limit:
            running += 1
            peak = max(peak, running)
            await asyncio.sleep(0.01)
            running -= 1
            return i

    print(await asyncio.gather(*(limited(i) for i in range(6))), "peak:", peak)

    # 3. a deadline for slow work
    try:
        async with asyncio.timeout(0.05):
            await asyncio.sleep(1)
    except TimeoutError:
        print("gave up after 0.05s")

    # 4. TaskGroup: if any task fails, the others are cancelled and the
    #    errors arrive together in an ExceptionGroup (catch with except*)
    try:
        async with asyncio.TaskGroup() as tg:
            tg.create_task(call(1))
            tg.create_task(call(3))
    except* ValueError as group:
        print("TaskGroup errors:", [str(e) for e in group.exceptions])


asyncio.run(main())
```

<details><summary>Output</summary>

```text
[10, 20, ValueError('item 3 failed'), 40]
[0, 1, 2, 3, 4, 5] peak: 2
gave up after 0.05s
TaskGroup errors: ['item 3 failed']
```
</details>

`gather` re-raises the first error as-is, while a `TaskGroup` wraps errors in
an `ExceptionGroup`. If you want callers to catch plain exceptions (as the
project does), prefer `gather`.

### Async HTTP

`httpx.AsyncClient` has the same API as `Client`, with `await`:

> **Try it**

```python
import asyncio
import time

import httpx


async def fake_weather(request: httpx.Request) -> httpx.Response:
    await asyncio.sleep(0.1)  # every call takes 0.1s
    city = request.url.params["city"]
    return httpx.Response(200, json={"city": city, "temp_c": len(city) * 6})


async def main() -> None:
    cities = ["Pune", "Oslo", "Lima", "Accra", "Hanoi"]
    transport = httpx.MockTransport(fake_weather)
    async with httpx.AsyncClient(transport=transport) as client:
        t0 = time.perf_counter()
        responses = await asyncio.gather(
            *(client.get("https://weather.example/now", params={"city": c}) for c in cities)
        )
        print({r.json()["city"]: r.json()["temp_c"] for r in responses})
        print(f"{len(cities)} calls in {time.perf_counter() - t0:.1f}s")


asyncio.run(main())
```

<details><summary>Output</summary>

```text
{'Pune': 24, 'Oslo': 24, 'Lima': 24, 'Accra': 30, 'Hanoi': 30}
5 calls in 0.1s
```
</details>

**Testing async code:** a normal test can call `asyncio.run(...)` around the
coroutine. That's what this repo does, so no plugin is needed. Bigger
projects often add `pytest-asyncio` to write `async def test_...` directly.

> **Practice**
>
> - `p08_async_fetch_all.py`: fetch many URLs concurrently with a concurrency
>   limit, keep the input order, and capture per-URL errors

---

## 8. FastAPI: serving your own API

FastAPI builds an HTTP API from **type-hinted functions**. Parameters,
request bodies and responses are declared with the same Pydantic models you
just learned. FastAPI validates input (returning `422` with details), converts
output, and generates interactive docs at `/docs`.

| Express (Node) | FastAPI |
|----------------|---------|
| `app.get("/tasks/:id", (req, res) => ...)` | `@app.get("/tasks/{task_id}")` + `def get_task(task_id: int)` |
| `req.query.limit` | a function parameter `limit: int = 10` |
| `req.body` + manual validation | a Pydantic model parameter `body: TaskIn` |
| `res.status(404).json(...)` | `raise HTTPException(status_code=404, detail=...)` |
| middleware / DI by hand | `Depends(...)` |

> **Try it**

```python
from typing import Annotated, Literal

from fastapi import FastAPI, HTTPException, Query
from fastapi.testclient import TestClient
from pydantic import BaseModel, Field

app = FastAPI(title="Tasks")


class TaskIn(BaseModel):  # what clients send
    title: str = Field(min_length=3)
    priority: Literal["low", "high"] = "low"


class Task(TaskIn):  # what we return
    id: int
    done: bool = False


DB: dict[int, Task] = {}  # in-memory "database" for the demo


@app.post("/tasks", status_code=201)
def create_task(body: TaskIn) -> Task:  # JSON body -> validated TaskIn
    task = Task(id=len(DB) + 1, **body.model_dump())
    DB[task.id] = task
    return task


@app.get("/tasks/{task_id}")
def get_task(task_id: int) -> Task:  # path parameter, converted to int
    if task_id not in DB:
        raise HTTPException(status_code=404, detail="task not found")
    return DB[task_id]


@app.get("/tasks")
def list_tasks(
    priority: Literal["low", "high"] | None = None,  # optional query param
    limit: Annotated[int, Query(ge=1, le=100)] = 10,  # with constraints
) -> list[Task]:
    tasks = [t for t in DB.values() if priority is None or t.priority == priority]
    return tasks[:limit]


client = TestClient(app)  # calls the app in-process; no server needed
r = client.post("/tasks", json={"title": "Write README", "priority": "high"})
print(r.status_code, r.json())
client.post("/tasks", json={"title": "Fix login bug"})
print([t["title"] for t in client.get("/tasks", params={"priority": "high"}).json()])
r = client.get("/tasks/99")
print(r.status_code, r.json())
bad = client.post("/tasks", json={"title": "x", "priority": "urgent"})
print(bad.status_code, [err["loc"] for err in bad.json()["detail"]])
print(client.get("/tasks", params={"limit": 0}).status_code)
```

<details><summary>Output</summary>

```text
201 {'title': 'Write README', 'priority': 'high', 'id': 1, 'done': False}
['Write README']
404 {'detail': 'task not found'}
422 [['body', 'title'], ['body', 'priority']]
422
```
</details>

> **Run it as a real server**: save the snippet above **without** the
> `client = ...` lines as `playground/tasks_api.py`, then:
>
> ```bash
> uv run fastapi dev playground/tasks_api.py
> ```
>
> Open http://127.0.0.1:8000/docs. Every endpoint is listed and you can call
> it from the browser. `fastapi dev` reloads on every save. In production use
> `uv run fastapi run ...` (or `uvicorn module:app` with several workers).

### Dependencies (`Depends`)

A dependency is a function FastAPI calls for you and passes into your
endpoint: settings, a database session, an HTTP client, the current user.
Tests can swap any dependency with `app.dependency_overrides`, which is how
you test an endpoint without calling the real services behind it:

> **Try it**

```python
from typing import Annotated

from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient


class RateService:
    def usd_to(self, currency: str) -> float:
        raise RuntimeError("would call a real exchange-rate API")


def get_rates() -> RateService:
    return RateService()


app = FastAPI()


@app.get("/price")
def price(
    usd: float, currency: str, rates: Annotated[RateService, Depends(get_rates)]
) -> dict:
    return {"currency": currency, "amount": round(usd * rates.usd_to(currency), 2)}


class FakeRates:
    def usd_to(self, currency: str) -> float:
        return {"INR": 83.0, "EUR": 0.92}[currency]


app.dependency_overrides[get_rates] = FakeRates  # tests only
client = TestClient(app)
print(client.get("/price", params={"usd": 10, "currency": "INR"}).json())
print(client.get("/price", params={"usd": "ten", "currency": "INR"}).status_code)
```

<details><summary>Output</summary>

```text
{'currency': 'INR', 'amount': 830.0}
422
```
</details>

### Good to know

- **`def` or `async def` endpoints?** Use `async def` when the endpoint awaits
  async libraries (httpx.AsyncClient, async DB drivers). Plain `def` endpoints
  run in a thread pool, so blocking code there doesn't freeze the server.
  Never block inside `async def`.
- **Shared resources** (one `httpx.AsyncClient` for the whole app) are
  created in a **lifespan** function, which runs at startup and shutdown. The
  project shows the pattern.
- **Status codes:** set `status_code=201` on creates; raise `HTTPException`
  for errors; let validation produce `422`; map upstream failures to `502`.
- **CORS:** browsers block calls from other origins until you add
  `CORSMiddleware`. You'll need it when a frontend calls your API.

> **Practice**
>
> - `p09_fastapi_tickets.py`: a small CRUD API for support tickets
> - `p10_fastapi_dependencies.py`: inject a rate provider, map its errors to
>   HTTP status codes, and test with overrides

---

## 9. Project: Trip Planner API

Combine the day into one service:

```http
GET /trips/Lisbon?days=3&home=INR
```

It geocodes the city, then **concurrently** fetches the weather forecast and
the exchange rate from three free public APIs. It validates every response
with Pydantic, degrades gracefully when the optional exchange rate fails, and
maps errors to 404 / 422 / 502. The 32 tests run against a fake upstream built
with `MockTransport`, so they're fast and never touch the network.

Start with [project/README.md](project/README.md), then:

```bash
uv run pytest day3_apis_and_services/project            # your definition of done
cd day3_apis_and_services/project && uv run fastapi dev trip_planner/api.py
```

The reference implementation is in `solutions/project/`.

---

## 10. Day 3 checklist

- [ ] Explain methods, idempotency, and which status codes are worth retrying
- [ ] Make GET/POST calls with httpx: params, JSON bodies, headers, timeouts
- [ ] Handle `HTTPStatusError`, `TimeoutException` and `RequestError` separately
- [ ] Fake an API with `httpx.MockTransport` for tests
- [ ] Write a retry with exponential backoff, a cap and `Retry-After`
- [ ] Wrap cursor pagination in a generator
- [ ] Keep secrets in env vars / `.env` (git-ignored) and load them with pydantic-settings and `SecretStr`
- [ ] Model and validate nested data with Pydantic: constraints, validators, aliases, JSON Schema
- [ ] Explain when async helps; use `gather`, `Semaphore`, `asyncio.timeout`, `TaskGroup`
- [ ] Build FastAPI endpoints with path/query/body parameters and proper status codes
- [ ] Use `Depends` and override dependencies in tests
- [ ] All 10 practice files pass, and the project's 32 tests are green
