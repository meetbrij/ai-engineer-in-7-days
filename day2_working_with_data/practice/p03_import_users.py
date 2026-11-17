"""P03 - Import Users with Logging  [Easy]

Original problem (not from LeetCode).

Import user rows (dicts of strings, as csv.DictReader produces them).
Bad rows must NOT stop the import: skip them, log why, and carry on.

import_users(rows) -> (users, skipped_count)

For each row (number rows from 1):
  user_id      must be non-blank after stripping   reason: "missing user_id"
  email        must contain "@"                     reason: "invalid email"
  signup_date  must be an ISO date like 2026-03-05  reason: "invalid signup_date"
Check in that order; the first failing check is the reason.

A good row becomes {"user_id": stripped, "email": stripped lower-case,
                    "signup_date": a datetime.date}.
For each bad row log a WARNING:   "row <n> skipped: <reason>"
At the end log one INFO:          "imported <good> users, skipped <bad>"

Use the module-level `logger` below (lazy %-style arguments, not f-strings).

Concepts: logging levels and messages, try/except around parsing,
          the tests use pytest's caplog fixture to read your logs.

Run the tests:
    uv run pytest day2_working_with_data/practice/p03_import_users.py
"""

import logging
import sys
from datetime import date

logger = logging.getLogger("importer")


def _problem(row: dict[str, str]) -> str | None:
    if not row.get("user_id", "").strip():
        return "missing user_id"
    if "@" not in row.get("email", ""):
        return "invalid email"
    try:
        date.fromisoformat(row.get("signup_date", "").strip())
    except ValueError:
        return "invalid signup_date"
    return None


def import_users(rows: list[dict[str, str]]) -> tuple[list[dict], int]:
    users, skipped = [], 0
    for n, row in enumerate(rows, start=1):
        if reason := _problem(row):
            logger.warning("row %d skipped: %s", n, reason)
            skipped += 1
            continue
        print("appending row ", n)
        users.append(
            {
                "user_id": row["user_id"].strip(),
                "email": row["email"].strip().lower(),
                "signup_date": date.fromisoformat(row["signup_date"].strip()),
            }
        )
    logger.info("imported %d users, skipped %d", len(users), skipped)
    return users, skipped


ROWS = [
    {"user_id": "u1", "email": "Asha@X.com ", "signup_date": "2026-01-05"},
    {"user_id": "  ", "email": "ravi@x.com", "signup_date": "2026-01-06"},
    {"user_id": "u3", "email": "meera.x.com", "signup_date": "2026-01-07"},
    {"user_id": "u4", "email": "john@x.com", "signup_date": "07/01/2026"},
    {"user_id": " u5", "email": "farah@x.com", "signup_date": "2026-02-29"},
    {"user_id": "u6", "email": "li@x.com", "signup_date": " 2026-03-01 "},
]

users, skipped = import_users(ROWS)
print(users, skipped)


# --- Tests: don't edit below this line ---------------------------------------


def test_good_rows_are_cleaned(caplog):
    users, skipped = import_users(ROWS)
    assert skipped == 4
    assert users == [
        {"user_id": "u1", "email": "asha@x.com", "signup_date": date(2026, 1, 5)},
        {"user_id": "u6", "email": "li@x.com", "signup_date": date(2026, 3, 1)},
    ]


def test_each_bad_row_logs_a_warning(caplog):
    with caplog.at_level(logging.INFO, logger="importer"):
        import_users(ROWS)
    warnings = [r.getMessage() for r in caplog.records if r.levelno == logging.WARNING]
    assert warnings == [
        "row 2 skipped: missing user_id",
        "row 3 skipped: invalid email",
        "row 4 skipped: invalid signup_date",
        "row 5 skipped: invalid signup_date",  # 2026 is not a leap year
    ]


def test_summary_is_logged_at_info(caplog):
    with caplog.at_level(logging.INFO, logger="importer"):
        import_users(ROWS)
    last = caplog.records[-1]
    assert last.levelname == "INFO"
    assert last.getMessage() == "imported 2 users, skipped 4"
    assert last.name == "importer"


def test_empty_input(caplog):
    assert import_users([]) == ([], 0)
