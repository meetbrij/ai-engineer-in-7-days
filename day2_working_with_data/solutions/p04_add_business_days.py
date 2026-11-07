"""P04 - Add Business Days  [Easy]  - SOLUTION

Original problem (not from LeetCode).

Support SLAs and payment settlement both count *business* days.

add_business_days(start, days, holidays=frozenset()) returns the date that
is `days` business days after `start`. Business days are Monday to Friday,
excluding any date in `holidays`.

- days == 0 returns start unchanged (even on a weekend)
- days < 0 raises ValueError("days must be >= 0")
- counting starts on the day AFTER start

Examples (2026-03-06 is a Friday):
    add_business_days(date(2026, 3, 6), 1)  -> date(2026, 3, 9)   Monday
    add_business_days(date(2026, 3, 6), 5)  -> date(2026, 3, 13)
    add_business_days(date(2026, 3, 6), 1, holidays={date(2026, 3, 9)})
                                            -> date(2026, 3, 10)

Concepts: date, timedelta, weekday() (Monday=0), while loops, sets.

Run the tests:
    uv run pytest day2_working_with_data/solutions/p04_add_business_days.py
"""

from datetime import date, timedelta

import pytest


def add_business_days(
    start: date, days: int, holidays: set[date] | frozenset[date] = frozenset()
) -> date:
    if days < 0:
        raise ValueError("days must be >= 0")
    current, remaining = start, days
    while remaining > 0:
        current += timedelta(days=1)
        if current.weekday() < 5 and current not in holidays:  # Mon-Fri
            remaining -= 1
    return current


# --- Tests: don't edit below this line ---------------------------------------

FRI = date(2026, 3, 6)


def test_skips_weekend():
    assert add_business_days(FRI, 1) == date(2026, 3, 9)
    assert add_business_days(FRI, 5) == date(2026, 3, 13)


def test_within_a_week():
    assert add_business_days(date(2026, 3, 2), 3) == date(2026, 3, 5)  # Mon -> Thu


def test_zero_days_returns_start():
    assert add_business_days(FRI, 0) == FRI
    assert add_business_days(date(2026, 3, 7), 0) == date(2026, 3, 7)  # Saturday


def test_starting_on_weekend():
    assert add_business_days(date(2026, 3, 7), 1) == date(2026, 3, 9)  # Sat -> Mon


def test_holidays_are_skipped():
    holidays = {date(2026, 3, 9), date(2026, 3, 10)}
    assert add_business_days(FRI, 1, holidays=holidays) == date(2026, 3, 11)


def test_across_month_and_year():
    assert add_business_days(date(2026, 12, 30), 3) == date(2027, 1, 4)
    assert add_business_days(date(2026, 1, 1), 20) == date(2026, 1, 29)


def test_negative_days_rejected():
    with pytest.raises(ValueError, match="days must be >= 0"):
        add_business_days(FRI, -1)


def test_returns_new_object_type():
    assert isinstance(add_business_days(FRI, 2), date)
    assert add_business_days(FRI, 2) - FRI == timedelta(days=4)
