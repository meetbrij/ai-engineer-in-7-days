"""P09 - Per-User Rate Limit and Token Budget  [Medium]  - SOLUTION

Original problem (not from LeetCode).

LLM endpoints are expensive, so limit each user twice: how fast they can
send requests, and how many tokens they can use per day (OWASP LLM10,
unbounded consumption). Both classes take a `clock` function so tests can
control time.

TokenBucket(capacity, refill_per_sec, clock=time.monotonic)
  - Starts full (tokens == capacity).
  - allow(cost=1.0) -> bool: first refill by (now - last) * refill_per_sec,
    capped at capacity; then if tokens >= cost, subtract cost and return
    True, else return False (and take nothing).
  - wait_time(cost=1.0) -> float: seconds until `cost` tokens would be
    available (0.0 if they already are). Refill first, like allow().

UserLimiter(requests_per_minute, daily_token_budget, clock=time.time)
  - One TokenBucket per user, created on first use, with capacity
    requests_per_minute and refill requests_per_minute / 60 per second,
    sharing the limiter's clock.
  - check(user) -> Decision(allowed, reason, retry_after):
      1. Budget first: if the user's tokens used TODAY are >= the budget,
         Decision(False, "budget_exhausted", seconds until the next UTC
         midnight), and don't touch the bucket.
      2. Then the bucket: allowed -> Decision(True, "ok", 0.0); not allowed
         -> Decision(False, "rate_limited", bucket wait time).
      retry_after is rounded to 2 decimals.
  - record_usage(user, tokens): add tokens to the user's total for today.
  - remaining_budget(user) -> int: budget minus today's usage, never below 0.
  - "Today" is the UTC date of clock(): usage from earlier days doesn't count.

Concepts: the token bucket algorithm, injectable clocks, UTC dates.

Run the tests:
    uv run pytest day7_production_and_cloud/solutions/p09_rate_limiter.py
"""

import time
from collections import defaultdict
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta


@dataclass(frozen=True)
class Decision:
    allowed: bool
    reason: str  # "ok" | "rate_limited" | "budget_exhausted"
    retry_after: float


class TokenBucket:
    def __init__(self, capacity: float, refill_per_sec: float, clock=time.monotonic):
        self.capacity = capacity
        self.refill_per_sec = refill_per_sec
        self.clock = clock
        self.tokens = capacity
        self.last = clock()

    def _refill(self) -> None:
        now = self.clock()
        self.tokens = min(
            self.capacity, self.tokens + (now - self.last) * self.refill_per_sec
        )
        self.last = now

    def allow(self, cost: float = 1.0) -> bool:
        self._refill()
        if self.tokens >= cost:
            self.tokens -= cost
            return True
        return False

    def wait_time(self, cost: float = 1.0) -> float:
        self._refill()
        if self.tokens >= cost:
            return 0.0
        return (cost - self.tokens) / self.refill_per_sec


class UserLimiter:
    def __init__(
        self, requests_per_minute: int, daily_token_budget: int, clock=time.time
    ):
        self.rpm = requests_per_minute
        self.budget = daily_token_budget
        self.clock = clock
        self.buckets: dict[str, TokenBucket] = {}
        self.usage: dict[tuple[str, str], int] = defaultdict(
            int
        )  # (user, day) -> tokens

    def _today(self) -> str:
        return datetime.fromtimestamp(self.clock(), UTC).date().isoformat()

    def _bucket(self, user: str) -> TokenBucket:
        if user not in self.buckets:
            self.buckets[user] = TokenBucket(self.rpm, self.rpm / 60, self.clock)
        return self.buckets[user]

    def check(self, user: str) -> Decision:
        if self.usage[(user, self._today())] >= self.budget:
            now = datetime.fromtimestamp(self.clock(), UTC)
            midnight = datetime.combine(
                now.date() + timedelta(days=1), datetime.min.time(), UTC
            )
            return Decision(
                False, "budget_exhausted", round((midnight - now).total_seconds(), 2)
            )
        bucket = self._bucket(user)
        if bucket.allow():
            return Decision(True, "ok", 0.0)
        return Decision(False, "rate_limited", round(bucket.wait_time(), 2))

    def record_usage(self, user: str, tokens: int) -> None:
        self.usage[(user, self._today())] += tokens

    def remaining_budget(self, user: str) -> int:
        return max(0, self.budget - self.usage[(user, self._today())])


# --- Tests: don't edit below this line ---------------------------------------


class FakeClock:
    def __init__(self, start: float = 0.0):
        self.now = start

    def __call__(self) -> float:
        return self.now

    def advance(self, seconds: float) -> None:
        self.now += seconds


NOON = datetime(2026, 12, 22, 12, 0, tzinfo=UTC).timestamp()


def test_bucket_starts_full_and_drains():
    clock = FakeClock()
    bucket = TokenBucket(3, 1.0, clock)
    assert [bucket.allow() for _ in range(4)] == [True, True, True, False]


def test_bucket_refills_but_not_beyond_capacity():
    clock = FakeClock()
    bucket = TokenBucket(2, 0.5, clock)
    bucket.allow(2)
    assert bucket.wait_time() == 2.0
    clock.advance(1)
    assert bucket.allow() is False  # only 0.5 tokens so far
    clock.advance(1)
    assert bucket.allow() is True
    clock.advance(100)
    assert bucket.allow(2) is True
    assert bucket.allow() is False


def test_bucket_failed_allow_takes_nothing():
    bucket = TokenBucket(1, 1.0, FakeClock())
    assert bucket.allow(5) is False
    assert bucket.allow(1) is True


def test_user_rate_limit():
    clock = FakeClock(NOON)
    limiter = UserLimiter(requests_per_minute=2, daily_token_budget=10_000, clock=clock)
    assert limiter.check("asha") == Decision(True, "ok", 0.0)
    assert limiter.check("asha") == Decision(True, "ok", 0.0)
    assert limiter.check("asha") == Decision(False, "rate_limited", 30.0)
    assert limiter.check("ravi").allowed is True  # separate bucket
    clock.advance(30)
    assert limiter.check("asha").allowed is True


def test_daily_budget():
    clock = FakeClock(NOON)
    limiter = UserLimiter(requests_per_minute=100, daily_token_budget=1000, clock=clock)
    limiter.record_usage("asha", 600)
    assert limiter.remaining_budget("asha") == 400
    assert limiter.check("asha").allowed is True
    limiter.record_usage("asha", 500)
    assert limiter.remaining_budget("asha") == 0
    assert limiter.check("asha") == Decision(False, "budget_exhausted", 12 * 3600.0)
    assert limiter.remaining_budget("ravi") == 1000


def test_budget_resets_at_utc_midnight():
    clock = FakeClock(NOON)
    limiter = UserLimiter(requests_per_minute=100, daily_token_budget=100, clock=clock)
    limiter.record_usage("asha", 100)
    assert limiter.check("asha").reason == "budget_exhausted"
    clock.advance(12 * 3600)  # exactly midnight UTC
    assert limiter.check("asha").reason == "ok"
    assert limiter.remaining_budget("asha") == 100


def test_budget_check_does_not_use_the_bucket():
    clock = FakeClock(NOON)
    limiter = UserLimiter(requests_per_minute=1, daily_token_budget=10, clock=clock)
    limiter.record_usage("asha", 10)
    for _ in range(3):
        assert limiter.check("asha").reason == "budget_exhausted"
    clock.advance(12 * 3600)
    assert limiter.check("asha").reason == "ok"
