"""P08 - Count Events from JSON Lines  [Medium]  - SOLUTION

Original problem (not from LeetCode).

A product-analytics pipeline writes one JSON event per line:

    {"ts": "2026-03-05T10:00:00Z", "user": "u1", "type": "click"}

count_events(path, start, end) returns (counts, skipped):
  counts   {user: {type: count}} for events with start <= ts < end
  skipped  number of non-blank lines that are invalid JSON, or that lack
           any of "ts", "user", "type", or whose ts isn't a valid ISO datetime

start and end are timezone-aware datetimes (UTC is datetime.UTC,
the same object as timezone.utc). Timestamps in the file are
ISO 8601 with "Z" or an offset like "+05:30". datetime.fromisoformat
handles both, and aware datetimes compare correctly across time zones.
Blank lines are ignored. Read line by line.

Concepts: JSON Lines, json.loads + JSONDecodeError, aware datetimes,
          defaultdict / nested dicts.

Run the tests:
    uv run pytest day2_working_with_data/solutions/p08_jsonl_events.py
"""

import json
from collections import defaultdict
from datetime import UTC, datetime
from pathlib import Path

import pytest


def count_events(
    path: Path, start: datetime, end: datetime
) -> tuple[dict[str, dict[str, int]], int]:
    counts: defaultdict[str, defaultdict[str, int]] = defaultdict(
        lambda: defaultdict(int)
    )
    skipped = 0
    with path.open(encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            try:
                event = json.loads(line)
                ts = datetime.fromisoformat(event["ts"])
                user, kind = event["user"], event["type"]
            except (json.JSONDecodeError, KeyError, TypeError, ValueError):
                skipped += 1
                continue
            if start <= ts < end:
                counts[user][kind] += 1
    # convert the nested defaultdicts to plain dicts for a clean result
    return {user: dict(kinds) for user, kinds in counts.items()}, skipped


# --- Tests: don't edit below this line ---------------------------------------

LINES = [
    '{"ts": "2026-03-05T09:59:59Z", "user": "u1", "type": "click"}',
    '{"ts": "2026-03-05T10:00:00Z", "user": "u1", "type": "click"}',
    '{"ts": "2026-03-05T10:30:00Z", "user": "u1", "type": "purchase"}',
    '{"ts": "2026-03-05T16:00:00+05:30", "user": "u2", "type": "click"}',
    "",
    '{"ts": "2026-03-05T11:00:00Z", "user": "u2", "type": "click"}',
    "not json at all",
    '{"ts": "2026-03-05T10:15:00Z", "user": "u3"}',
    '{"ts": "yesterday", "user": "u3", "type": "click"}',
    '["a", "list"]',
    '{"ts": "2026-03-05T10:59:59+00:00", "user": "u3", "type": "view"}',
]
START = datetime(2026, 3, 5, 10, 0, tzinfo=UTC)
END = datetime(2026, 3, 5, 11, 0, tzinfo=UTC)


@pytest.fixture
def events_file(tmp_path):
    path = tmp_path / "events.jsonl"
    path.write_text("\n".join(LINES) + "\n", encoding="utf-8")
    return path


def test_counts_in_window(events_file):
    counts, _ = count_events(events_file, START, END)
    assert counts == {
        "u1": {"click": 1, "purchase": 1},
        "u2": {"click": 1},  # 16:00+05:30 is 10:30 UTC
        "u3": {"view": 1},
    }


def test_skipped_lines(events_file):
    _, skipped = count_events(events_file, START, END)
    assert skipped == 4  # bad JSON, missing type, bad ts, a list


def test_result_is_plain_dicts(events_file):
    counts, _ = count_events(events_file, START, END)
    assert type(counts) is dict
    assert all(type(v) is dict for v in counts.values())
