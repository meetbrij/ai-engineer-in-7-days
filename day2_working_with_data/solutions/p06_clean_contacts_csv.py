"""P06 - Clean a Contacts CSV  [Medium]  - SOLUTION

Original problem (not from LeetCode).

A CRM export (columns: name, email, phone, country) needs cleaning before
import. Write clean_contacts(src, dst) that reads src, writes a clean CSV to
dst, and returns stats.

For each row:
  name     strip, then title-case                 " mehta, ASHA " -> "Mehta, Asha"
  email    strip and lower-case. If it has no "@", skip the row (invalid)
  phone    keep only digits, plus a leading "+" if the original (stripped)
           value started with one                 "+91 98200-12345" -> "+919820012345"
  country  strip and upper-case                    " in " -> "IN"
Duplicates: if the cleaned email was already written, skip the row (duplicate).
Keep the first occurrence.

dst gets the header name,email,phone,country and the kept rows in input order.
Return {"read": n, "written": n, "skipped_invalid": n, "skipped_duplicate": n}.

Use csv.DictReader / csv.DictWriter and open files with newline="" and
encoding="utf-8". Names can contain commas (they're quoted in the file),
which is exactly why you use the csv module and not split(",").

Concepts: csv module, pathlib, sets for "seen" checks, str methods.

Run the tests:
    uv run pytest day2_working_with_data/solutions/p06_clean_contacts_csv.py
"""

import csv
from pathlib import Path

import pytest

FIELDS = ["name", "email", "phone", "country"]


def _clean_phone(raw: str) -> str:
    raw = raw.strip()
    digits = "".join(ch for ch in raw if ch.isdigit())
    return "+" + digits if raw.startswith("+") else digits


def clean_contacts(src: Path, dst: Path) -> dict[str, int]:
    stats = {"read": 0, "written": 0, "skipped_invalid": 0, "skipped_duplicate": 0}
    seen: set[str] = set()

    with (
        src.open(newline="", encoding="utf-8") as fin,
        dst.open("w", newline="", encoding="utf-8") as fout,
    ):
        writer = csv.DictWriter(fout, fieldnames=FIELDS)
        writer.writeheader()
        for row in csv.DictReader(fin):
            stats["read"] += 1
            email = row["email"].strip().lower()
            if "@" not in email:
                stats["skipped_invalid"] += 1
                continue
            if email in seen:
                stats["skipped_duplicate"] += 1
                continue
            seen.add(email)
            writer.writerow(
                {
                    "name": row["name"].strip().title(),
                    "email": email,
                    "phone": _clean_phone(row["phone"]),
                    "country": row["country"].strip().upper(),
                }
            )
            stats["written"] += 1
    return stats


# --- Tests: don't edit below this line ---------------------------------------

RAW = """name,email,phone,country
" mehta, ASHA ", Asha@Example.com ,+91 98200-12345, in
Ravi Kumar,ravi@example.com,(022) 555 0199,IN
Ravi K,RAVI@example.com ,022 555 0199,in
No Email,,12345,us
Bad Email,bob.example.com,999,US
Li Wei,li@example.cn,+86-10-5555-0000,cn
"""


@pytest.fixture
def files(tmp_path):
    src = tmp_path / "contacts.csv"
    src.write_text(RAW, encoding="utf-8")
    return src, tmp_path / "clean.csv"


def test_stats(files):
    src, dst = files
    assert clean_contacts(src, dst) == {
        "read": 6,
        "written": 3,
        "skipped_invalid": 2,
        "skipped_duplicate": 1,
    }


def test_output_rows(files):
    src, dst = files
    clean_contacts(src, dst)
    with dst.open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    assert rows == [
        {
            "name": "Mehta, Asha",
            "email": "asha@example.com",
            "phone": "+919820012345",
            "country": "IN",
        },
        {
            "name": "Ravi Kumar",
            "email": "ravi@example.com",
            "phone": "0225550199",
            "country": "IN",
        },
        {
            "name": "Li Wei",
            "email": "li@example.cn",
            "phone": "+861055550000",
            "country": "CN",
        },
    ]


def test_header_and_quoting(files):
    src, dst = files
    clean_contacts(src, dst)
    lines = dst.read_text(encoding="utf-8").splitlines()
    assert lines[0] == "name,email,phone,country"
    assert lines[1].startswith('"Mehta, Asha",')  # csv quotes the comma for you
