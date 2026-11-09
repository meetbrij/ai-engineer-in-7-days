"""P01 - Parse Retry-After  [Easy]  - SOLUTION

Original problem (not from LeetCode).

When an API says "slow down" (429) or "try later" (503), it often sends a
Retry-After header, in one of two formats (RFC 9110):

    Retry-After: 120                              (delay in seconds)
    Retry-After: Wed, 11 Nov 2026 07:28:00 GMT    (an HTTP date)

retry_after_seconds(value, now) returns how many seconds to wait, as a float:
  - None or a blank string               -> None
  - digits (after stripping)             -> that many seconds, e.g. " 30 " -> 30.0
  - an HTTP date                         -> seconds from `now` until that date,
                                            never negative (a past date -> 0.0)
  - anything else (junk, negative "-5")  -> None

`now` is a timezone-aware datetime (passed in so tests don't depend on the
real clock).

Hint: email.utils.parsedate_to_datetime("Wed, 11 Nov 2026 07:28:00 GMT")
returns an aware datetime. It raises ValueError or TypeError on junk.

Concepts: HTTP headers, datetime arithmetic, defensive parsing.

Run the tests:
    uv run pytest day3_apis_and_services/solutions/p01_retry_after.py
"""

from datetime import UTC, datetime
from email.utils import parsedate_to_datetime

import pytest


def retry_after_seconds(value: str | None, now: datetime) -> float | None:
    if value is None or not value.strip():
        return None
    value = value.strip()
    if value.isdigit():  # "-5" isn't all digits, so negatives fall through
        return float(value)
    try:
        when = parsedate_to_datetime(value)
    except (TypeError, ValueError):
        return None
    if when.tzinfo is None:  # very old date formats can come back naive
        when = when.replace(tzinfo=UTC)
    return max(0.0, (when - now).total_seconds())


# --- Tests: don't edit below this line ---------------------------------------

NOW = datetime(2026, 11, 11, 7, 26, 0, tzinfo=UTC)


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("120", 120.0),
        (" 30 ", 30.0),
        ("0", 0.0),
        ("Wed, 11 Nov 2026 07:28:00 GMT", 120.0),
        ("Wed, 11 Nov 2026 07:26:30 GMT", 30.0),
        ("Wed, 11 Nov 2026 07:00:00 GMT", 0.0),  # already in the past
    ],
)
def test_valid(value, expected):
    assert retry_after_seconds(value, NOW) == pytest.approx(expected)


@pytest.mark.parametrize(
    "value", [None, "", "   ", "soon", "-5", "1.5", "Someday 2026"]
)
def test_invalid(value):
    assert retry_after_seconds(value, NOW) is None


def test_returns_float():
    assert isinstance(retry_after_seconds("7", NOW), float)
