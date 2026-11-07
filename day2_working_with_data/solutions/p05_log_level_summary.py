"""P05 - Log Level Summary  [Easy]  - SOLUTION

Original problem (not from LeetCode).

Summarise an application log file. Each line looks like:

    2026-03-05 10:00:07 WARNING slow query on /orders

summarise_log(path) returns:
    {
      "counts":    {"INFO": 2, "WARNING": 1, ...}   one key per level seen
      "first":     datetime of the first valid line (None if no valid lines)
      "last":      datetime of the last valid line  (None if no valid lines)
      "errors":    [messages of ERROR lines, in file order]
      "malformed": number of non-blank lines that don't fit the format
    }

A line is valid if it splits into: date, time, level, message (message may
contain spaces and may be empty), the date+time parse with
"%Y-%m-%d %H:%M:%S", and the level is one of DEBUG/INFO/WARNING/ERROR/CRITICAL.
Blank lines are ignored (not malformed). Read the file line by line with
open() and `with`, don't load it all at once. A missing file should raise
FileNotFoundError (just let open() raise it).

Concepts: pathlib, with/open, iterating lines, str.split(maxsplit=...),
          datetime.strptime, Counter. The tests write files into tmp_path.

Run the tests:
    uv run pytest day2_working_with_data/solutions/p05_log_level_summary.py
"""

from collections import Counter
from datetime import datetime
from pathlib import Path

import pytest

LEVELS = {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}


def summarise_log(path: Path) -> dict:
    counts: Counter[str] = Counter()
    first = last = None
    errors: list[str] = []
    malformed = 0

    with path.open(encoding="utf-8") as f:
        for line in f:
            line = line.rstrip("\n")
            if not line.strip():
                continue
            parts = line.split(" ", maxsplit=3)  # date, time, level, message
            if len(parts) < 3 or parts[2] not in LEVELS:
                malformed += 1
                continue
            try:
                ts = datetime.strptime(f"{parts[0]} {parts[1]}", "%Y-%m-%d %H:%M:%S")
            except ValueError:
                malformed += 1
                continue
            level = parts[2]
            message = parts[3] if len(parts) == 4 else ""
            counts[level] += 1
            first = first or ts
            last = ts
            if level == "ERROR":
                errors.append(message)

    return {
        "counts": dict(counts),
        "first": first,
        "last": last,
        "errors": errors,
        "malformed": malformed,
    }


# --- Tests: don't edit below this line ---------------------------------------

LOG = """2026-03-05 10:00:01 INFO service started
2026-03-05 10:00:07 WARNING slow query on /orders

2026-03-05 10:01:30 ERROR payment timeout for order 77
garbage line here
2026-03-05 25:00:00 INFO impossible hour
2026-03-05 10:02:00 TRACE unknown level
2026-03-05 10:05:00 ERROR
2026-03-05 10:09:59 INFO shutdown complete
"""


@pytest.fixture
def log_file(tmp_path):
    path = tmp_path / "app.log"
    path.write_text(LOG, encoding="utf-8")
    return path


def test_counts(log_file):
    assert summarise_log(log_file)["counts"] == {"INFO": 2, "WARNING": 1, "ERROR": 2}


def test_first_and_last(log_file):
    result = summarise_log(log_file)
    assert result["first"] == datetime(2026, 3, 5, 10, 0, 1)
    assert result["last"] == datetime(2026, 3, 5, 10, 9, 59)


def test_errors_and_malformed(log_file):
    result = summarise_log(log_file)
    assert result["errors"] == ["payment timeout for order 77", ""]
    assert result["malformed"] == 3


def test_empty_file(tmp_path):
    path = tmp_path / "empty.log"
    path.write_text("\n\n", encoding="utf-8")
    assert summarise_log(path) == {
        "counts": {},
        "first": None,
        "last": None,
        "errors": [],
        "malformed": 0,
    }


def test_missing_file(tmp_path):
    with pytest.raises(FileNotFoundError):
        summarise_log(tmp_path / "nope.log")
