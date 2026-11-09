"""P03 - Retry with Exponential Backoff  [Medium]  - SOLUTION

Original problem (not from LeetCode).

Write a reusable retry helper:

    call_with_retry(fn, *, attempts=4, base_delay=0.5, max_delay=8.0, sleep=time.sleep)

It calls fn() (no arguments) and returns its result. On failure it may retry:

  Retryable failures:
    - httpx.TransportError (timeouts, connection errors)
    - httpx.HTTPStatusError whose response status is 429, 500, 502, 503 or 504
  Anything else (e.g. a 404 HTTPStatusError, a ValueError) is re-raised
  immediately, with no retry.

  Wait before retry number n (n = 1, 2, 3, ...):
    delay = min(max_delay, base_delay * 2 ** (n - 1))
    BUT if the failure is an HTTPStatusError whose response has a Retry-After
    header with whole seconds (e.g. "3"), wait exactly that long instead
    (still capped at max_delay).
  Call sleep(delay) to wait. The tests pass a fake sleep that records the
  delays, so they run instantly.

  After `attempts` total calls have failed, re-raise the LAST exception.

The `[T]` after the function name is Python 3.12 generic syntax. It just says
"call_with_retry returns whatever type fn returns". You don't need to do
anything with it.

Concepts: exceptions as control flow, backoff maths, dependency injection
(the `sleep` parameter) for testability. You'll use this against LLM APIs.

Run the tests:
    uv run pytest day3_apis_and_services/solutions/p03_retry_with_backoff.py
"""

import time
from collections.abc import Callable

import httpx
import pytest

RETRYABLE_STATUS = {429, 500, 502, 503, 504}


def _is_retryable(exc: Exception) -> bool:
    if isinstance(exc, httpx.TransportError):
        return True
    if isinstance(exc, httpx.HTTPStatusError):
        return exc.response.status_code in RETRYABLE_STATUS
    return False


def _delay_for(
    exc: Exception, retry_number: int, base_delay: float, max_delay: float
) -> float:
    if isinstance(exc, httpx.HTTPStatusError):
        header = exc.response.headers.get("retry-after", "").strip()
        if header.isdigit():
            return min(max_delay, float(header))
    return min(max_delay, base_delay * 2 ** (retry_number - 1))


def call_with_retry[T](
    fn: Callable[[], T],
    *,
    attempts: int = 4,
    base_delay: float = 0.5,
    max_delay: float = 8.0,
    sleep: Callable[[float], None] = time.sleep,
) -> T:
    for attempt in range(1, attempts + 1):
        try:
            return fn()
        except Exception as exc:
            if not _is_retryable(exc) or attempt == attempts:
                raise  # bare raise keeps the original traceback
            sleep(_delay_for(exc, attempt, base_delay, max_delay))
    raise AssertionError("unreachable")


# --- Tests: don't edit below this line ---------------------------------------

REQUEST = httpx.Request("GET", "https://api.example/x")


def status_error(code: int, headers: dict | None = None) -> httpx.HTTPStatusError:
    response = httpx.Response(code, headers=headers, request=REQUEST)
    return httpx.HTTPStatusError(f"HTTP {code}", request=REQUEST, response=response)


class Flaky:
    """Fails with the given exceptions in order, then returns "ok"."""

    def __init__(self, *failures: Exception):
        self.failures = list(failures)
        self.calls = 0

    def __call__(self) -> str:
        self.calls += 1
        if self.failures:
            raise self.failures.pop(0)
        return "ok"


@pytest.fixture
def delays() -> list[float]:
    return []


def test_success_first_time(delays):
    fn = Flaky()
    assert call_with_retry(fn, sleep=delays.append) == "ok"
    assert (fn.calls, delays) == (1, [])


def test_retries_then_succeeds_with_backoff(delays):
    fn = Flaky(status_error(503), httpx.ConnectTimeout("slow"), status_error(500))
    assert call_with_retry(fn, sleep=delays.append) == "ok"
    assert fn.calls == 4
    assert delays == [0.5, 1.0, 2.0]


def test_delay_is_capped(delays):
    fn = Flaky(*[status_error(502) for _ in range(5)])
    call_with_retry(fn, attempts=6, base_delay=1, max_delay=5, sleep=delays.append)
    assert delays == [1, 2, 4, 5, 5]


def test_gives_up_and_reraises_last_error(delays):
    errors = [
        status_error(503),
        status_error(504),
        status_error(429),
        status_error(500),
    ]
    fn = Flaky(*errors)
    with pytest.raises(httpx.HTTPStatusError) as info:
        call_with_retry(fn, attempts=4, sleep=delays.append)
    assert info.value.response.status_code == 500
    assert fn.calls == 4
    assert len(delays) == 3


@pytest.mark.parametrize(
    "error", [status_error(404), status_error(401), ValueError("bug")]
)
def test_non_retryable_fails_immediately(error, delays):
    fn = Flaky(error)
    with pytest.raises(type(error)):
        call_with_retry(fn, sleep=delays.append)
    assert (fn.calls, delays) == (1, [])


def test_retry_after_header_wins(delays):
    fn = Flaky(
        status_error(429, {"Retry-After": "3"}),
        status_error(429, {"Retry-After": "60"}),
    )
    call_with_retry(fn, max_delay=10, sleep=delays.append)
    assert delays == [3.0, 10.0]  # second one capped at max_delay
