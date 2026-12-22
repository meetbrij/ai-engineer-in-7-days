"""P10 - Circuit Breaker and Response Cache  [Medium]  - SOLUTION

Original problem (not from LeetCode).

Two reliability tools for calls to a model provider. Both take a `clock`
so tests can control time.

CircuitBreaker(failure_threshold=3, reset_timeout=30.0, clock=time.monotonic)
  state -> "closed" | "open" | "half_open" (a property)
      "open" turns into "half_open" by itself once reset_timeout seconds
      have passed since it opened.
  call(fn, *args, **kwargs):
    - open: raise CircuitOpenError WITHOUT calling fn.
    - closed or half_open: call fn.
        success: return its result; the breaker becomes closed and the
                 failure count goes back to 0.
        exception: count a failure and re-raise. In half_open, one failure
                 opens the breaker again (with a new opened time). In closed,
                 it opens after failure_threshold failures IN A ROW.

TTLCache(ttl_seconds, max_items=1000, clock=time.monotonic)
  - get(key) -> the value, or None if missing or older than ttl_seconds
    (expired entries are removed). Counts self.hits and self.misses.
  - set(key, value): store it with the current time. When a NEW key would
    exceed max_items, evict the oldest-inserted entry first.
  - make_key(model, messages, **params) -> str (a staticmethod): the
    sha256 hex digest of json.dumps({"model": ..., "messages": ...,
    "params": params}, sort_keys=True). Same request -> same key, whatever
    the order of the params.

Concepts: state machines, properties, caching, hashing.

Run the tests:
    uv run pytest day7_production_and_cloud/solutions/p10_circuit_breaker.py
"""

import hashlib
import json
import time
from collections import OrderedDict

import pytest


class CircuitOpenError(Exception):
    """Raised instead of calling a provider that is failing."""


class CircuitBreaker:
    def __init__(
        self,
        failure_threshold: int = 3,
        reset_timeout: float = 30.0,
        clock=time.monotonic,
    ):
        self.failure_threshold = failure_threshold
        self.reset_timeout = reset_timeout
        self.clock = clock
        self.failures = 0
        self.opened_at: float | None = None

    @property
    def state(self) -> str:
        if self.opened_at is None:
            return "closed"
        if self.clock() - self.opened_at >= self.reset_timeout:
            return "half_open"
        return "open"

    def call(self, fn, *args, **kwargs):
        state = self.state
        if state == "open":
            raise CircuitOpenError("circuit open: failing fast")
        try:
            result = fn(*args, **kwargs)
        except Exception:
            self.failures += 1
            if state == "half_open" or self.failures >= self.failure_threshold:
                self.opened_at = self.clock()
            raise
        self.failures = 0
        self.opened_at = None
        return result


class TTLCache:
    def __init__(self, ttl_seconds: float, max_items: int = 1000, clock=time.monotonic):
        self.ttl = ttl_seconds
        self.max_items = max_items
        self.clock = clock
        self._items: OrderedDict[str, tuple[float, object]] = OrderedDict()
        self.hits = 0
        self.misses = 0

    def get(self, key: str):
        item = self._items.get(key)
        if item is not None and self.clock() - item[0] < self.ttl:
            self.hits += 1
            return item[1]
        if item is not None:
            del self._items[key]  # expired
        self.misses += 1
        return None

    def set(self, key: str, value) -> None:
        if key not in self._items and len(self._items) >= self.max_items:
            self._items.popitem(last=False)  # the oldest insertion
        self._items[key] = (self.clock(), value)

    @staticmethod
    def make_key(model: str, messages: list[dict], **params) -> str:
        payload = json.dumps(
            {"model": model, "messages": messages, "params": params}, sort_keys=True
        )
        return hashlib.sha256(payload.encode()).hexdigest()


# --- Tests: don't edit below this line ---------------------------------------


class FakeClock:
    def __init__(self):
        self.now = 0.0

    def __call__(self):
        return self.now


class Flaky:
    def __init__(self, *outcomes):
        self.outcomes = list(outcomes)
        self.calls = 0

    def __call__(self, x=None):
        self.calls += 1
        outcome = self.outcomes.pop(0)
        if isinstance(outcome, Exception):
            raise outcome
        return outcome


def test_opens_after_consecutive_failures():
    clock = FakeClock()
    breaker = CircuitBreaker(failure_threshold=2, reset_timeout=10, clock=clock)
    fn = Flaky(TimeoutError(), "ok", TimeoutError(), TimeoutError())
    with pytest.raises(TimeoutError):
        breaker.call(fn)
    assert breaker.call(fn) == "ok"  # success resets the count
    with pytest.raises(TimeoutError):
        breaker.call(fn)
    assert breaker.state == "closed"
    with pytest.raises(TimeoutError):
        breaker.call(fn)
    assert breaker.state == "open"


def test_open_fails_fast_then_half_open():
    clock = FakeClock()
    breaker = CircuitBreaker(failure_threshold=1, reset_timeout=10, clock=clock)
    fn = Flaky(ConnectionError(), "recovered")
    with pytest.raises(ConnectionError):
        breaker.call(fn)
    clock.now = 5
    with pytest.raises(CircuitOpenError):
        breaker.call(fn)
    assert fn.calls == 1  # not called while open
    clock.now = 10
    assert breaker.state == "half_open"
    assert breaker.call(fn) == "recovered"
    assert breaker.state == "closed"


def test_half_open_failure_reopens():
    clock = FakeClock()
    breaker = CircuitBreaker(failure_threshold=3, reset_timeout=10, clock=clock)
    fn = Flaky(*[ValueError()] * 4)
    for _ in range(3):
        with pytest.raises(ValueError):
            breaker.call(fn)
    clock.now = 15
    with pytest.raises(ValueError):
        breaker.call(fn)  # the trial call fails
    assert breaker.state == "open"
    clock.now = 24
    assert breaker.state == "open"  # timeout counts from the new failure
    clock.now = 25
    assert breaker.state == "half_open"


def test_passes_arguments():
    breaker = CircuitBreaker()
    assert breaker.call(lambda a, b=0: a + b, 2, b=3) == 5


def test_cache_hit_miss_and_expiry():
    clock = FakeClock()
    cache = TTLCache(ttl_seconds=60, clock=clock)
    assert cache.get("k") is None
    cache.set("k", "answer")
    clock.now = 59
    assert cache.get("k") == "answer"
    clock.now = 60
    assert cache.get("k") is None
    assert (cache.hits, cache.misses) == (1, 2)


def test_cache_eviction():
    cache = TTLCache(ttl_seconds=60, max_items=2, clock=FakeClock())
    cache.set("a", 1)
    cache.set("b", 2)
    cache.set("a", 10)  # update, not a new key: nothing evicted
    cache.set("c", 3)  # evicts "a", the oldest insertion
    assert (cache.get("a"), cache.get("b"), cache.get("c")) == (None, 2, 3)


def test_make_key():
    messages = [{"role": "user", "content": "hi"}]
    key = TTLCache.make_key("m", messages, temperature=0, max_tokens=50)
    assert key == TTLCache.make_key("m", messages, max_tokens=50, temperature=0)
    assert key != TTLCache.make_key("m", messages, temperature=0.7, max_tokens=50)
    assert key != TTLCache.make_key("other", messages, temperature=0, max_tokens=50)
    assert len(key) == 64
