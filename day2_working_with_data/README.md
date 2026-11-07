# Day 2 — Working with Data

Real systems spend most of their code on unglamorous work: reading files that
are slightly wrong, rejecting bad records without crashing, logging what
happened, and proving it all works with tests. Every AI app you build later
in the week (RAG ingestion, agent tools, eval pipelines) is built from these
pieces.

## How to use this page

Same as Day 1:

> **Try it**: copy the snippet into `playground/scratch.py`, predict the
> output, run `uv run playground/scratch.py`, then open the *Output* fold.

> **Practice**: open the named file in `practice/`, implement it, and run
> `uv run pytest day2_working_with_data/practice/<file>` until it's green.
> Answers are in `solutions/`.

Day 2 practice is **practical engineering tasks**, not LeetCode: parsing
money, validating sign-ups, cleaning CSVs, flattening API JSON, writing tests.

The day ends with a **project**: the Order Analytics CLI in `project/`, a
small multi-module program with its own test suite (section 12).

## Contents

1. [Setup](#1-setup)
2. [Errors and exceptions](#2-errors-and-exceptions)
3. [Logging](#3-logging)
4. [Modules, packages and command-line scripts](#4-modules-packages-and-command-line-scripts)
5. [Standard library essentials](#5-standard-library-essentials)
6. [Files and pathlib](#6-files-and-pathlib)
7. [CSV](#7-csv)
8. [JSON](#8-json)
9. [pandas](#9-pandas)
10. [Charts with matplotlib](#10-charts-with-matplotlib)
11. [Testing with pytest](#11-testing-with-pytest)
12. [Project: Order Analytics CLI](#12-project-order-analytics-cli)
13. [Day 2 checklist](#13-day-2-checklist)

---

## 1. Setup

Day 2 adds two libraries. They're already listed in `pyproject.toml`, so
just sync:

```bash
uv sync                     # installs pandas and matplotlib
uv run python -c "import pandas; print(pandas.__version__)"
```

(For your own projects the command was `uv add pandas matplotlib`.)

Sample data for the day lives in `day2_working_with_data/data/`:

| File | What's in it |
|------|--------------|
| `orders_messy.csv` | 288 e-commerce orders with real-world problems: mixed date formats, blank and negative quantities, `" 1,299.00 "` prices, inconsistent casing, duplicates |
| `products.csv` | 12 products with category, cost and list price |
| `customers.csv` | 20 customers with city and region |

Snippets that need a file create it themselves inside `playground/`, so they
run anywhere.

---

## 2. Errors and exceptions

When something goes wrong, Python **raises an exception**. If nothing
catches it, the program stops and prints a traceback (read it bottom-up: the
last line is the error, the lines above show where it happened).

| JavaScript | Python |
|------------|--------|
| `try { } catch (e) { } finally { }` | `try: ... except SomeError as e: ... finally: ...` |
| `throw new Error("msg")` | `raise ValueError("msg")` |
| `class MyError extends Error {}` | `class MyError(Exception): pass` |
| catch everything by default | name the exception types you expect |

### The exceptions you'll meet most

| Exception | Typical cause |
|-----------|---------------|
| `ValueError` | right type, bad value: `int("abc")` |
| `TypeError` | wrong type: `"3" + 4`, calling with the wrong arguments |
| `KeyError` | missing dict key: `d["nope"]` |
| `IndexError` | list index out of range |
| `AttributeError` | `None.upper()`, a typo in a method name |
| `FileNotFoundError` | opening a path that doesn't exist (a subclass of `OSError`) |
| `ZeroDivisionError` | `x / 0` |

They all inherit from `Exception`, so `except Exception` catches every
ordinary error. That's useful at the very top of a program, and a bug
magnet anywhere else.

### try / except / else / finally

> **Try it**

```python
def to_int(text):
    try:
        value = int(text)
    except ValueError as exc:  # only the error we expect
        print(f"  bad input {text!r}: {exc}")
        return None
    except TypeError:
        print(f"  not text at all: {text!r}")
        return None
    else:  # runs only if the try block raised nothing
        print(f"  parsed {value}")
        return value
    finally:  # ALWAYS runs: success, error, or return
        print("  (done)")


for raw in ["42", "4.2", None]:
    print(raw, "->", to_int(raw))
```

<details><summary>Output</summary>

```text
  parsed 42
  (done)
42 -> 42
  bad input '4.2': invalid literal for int() with base 10: '4.2'
  (done)
4.2 -> None
  not text at all: None
  (done)
None -> None
```
</details>

Rules of thumb:

- Keep the `try` block **small**: only the line that can fail.
- Catch **specific** exceptions. A bare `except:` also catches Ctrl+C and
  typos (`NameError`), hiding real bugs.
- Never silently `pass` in an `except` unless you've decided the error
  truly doesn't matter. At least log it.

### Raising, custom exceptions and chaining

Raise when a function can't do what its name promises. Define your own
exception when callers need to tell your error apart from others, and give
it attributes for the details:

> **Try it**

```python
class PaymentError(Exception):
    """Base class for everything that can go wrong with a payment."""


class InsufficientFunds(PaymentError):
    def __init__(self, needed: float, available: float):
        super().__init__(f"need {needed:.2f}, only {available:.2f} available")
        self.shortfall = needed - available


def pay(balance: float, amount: str) -> float:
    try:
        value = float(amount)
    except ValueError as exc:
        # `from exc` keeps the original error attached for debugging
        raise PaymentError(f"amount {amount!r} is not a number") from exc
    if value > balance:
        raise InsufficientFunds(value, balance)
    return balance - value


for attempt in ["30", "500", "ten"]:
    try:
        print("new balance:", pay(100.0, attempt))
    except InsufficientFunds as exc:  # most specific first
        print("declined:", exc, "| short by", exc.shortfall)
    except PaymentError as exc:
        print("error:", exc, "| caused by", type(exc.__cause__).__name__)
```

<details><summary>Output</summary>

```text
new balance: 70.0
declined: need 500.00, only 100.00 available | short by 400.0
error: amount 'ten' is not a number | caused by ValueError
```
</details>

A small hierarchy (`PaymentError` → `InsufficientFunds`) lets callers catch
broadly or narrowly. List `except` clauses from most to least specific.

### EAFP vs LBYL

Python style leans towards **EAFP** ("easier to ask forgiveness than
permission"): try it and handle the failure, instead of **LBYL** ("look
before you leap") checks that can drift out of sync with reality:

```python
# LBYL: check first (the file could still vanish between check and open)
if path.exists():
    text = path.read_text()

# EAFP: just do it, handle the failure
try:
    text = path.read_text()
except FileNotFoundError:
    text = ""
```

Both are fine for simple cases. For validating **user or file input**,
explicit checks with clear messages are usually better (next section).

### Validation: collect all the errors

When validating a form or a record, report **every** problem at once, not
just the first. Collect messages, then raise one exception that carries
them:

> **Try it**

```python
class ValidationError(Exception):
    def __init__(self, errors: dict[str, str]):
        super().__init__(f"{len(errors)} validation error(s)")
        self.errors = errors


def validate_shipment(data: dict) -> dict:
    errors = {}
    if not data.get("tracking_id", "").strip():
        errors["tracking_id"] = "required"
    weight = data.get("weight_kg")
    if not isinstance(weight, (int, float)) or weight <= 0:
        errors["weight_kg"] = "must be a positive number"
    if data.get("service") not in {"standard", "express"}:
        errors["service"] = "must be 'standard' or 'express'"
    if errors:
        raise ValidationError(errors)
    return data


try:
    validate_shipment({"tracking_id": " ", "weight_kg": -2, "service": "express"})
except ValidationError as exc:
    print(exc)
    for field, problem in exc.errors.items():
        print(f"  {field}: {problem}")
```

<details><summary>Output</summary>

```text
2 validation error(s)
  tracking_id: required
  weight_kg: must be a positive number
```
</details>

On Day 3, Pydantic does exactly this for you, with types.

> **Practice**
>
> - `p01_parse_money.py`: parse messy amounts, raise a custom exception with `from`
> - `p02_validate_signup.py`: collect all validation errors into one exception

---

## 3. Logging

`print()` is for program output. **Logging** is for telling operators what
the program is doing: it has levels, timestamps, module names, and can go to
the console, files or a log platform without changing your code.

| Level | Use for |
|-------|---------|
| `DEBUG` | detail you only want while debugging |
| `INFO` | normal milestones: "loaded 288 rows" |
| `WARNING` | something odd, but we carried on: "skipped bad row 17" |
| `ERROR` | an operation failed |
| `CRITICAL` | the program can't continue |

The pattern:

1. In every module: `logger = logging.getLogger(__name__)`. The logger is
   named after the module, e.g. `order_analytics.cleaning`.
2. In the **entry point only** (your `main()`), configure output once with
   `logging.basicConfig(...)`. Libraries never configure logging; they
   just log.
3. Pass values as arguments, `logger.info("loaded %d rows", n)`, not as an
   f-string. The message is only built if the level is enabled.

> **Try it**

```python
import logging
import sys

logging.basicConfig(
    level=logging.INFO,  # show INFO and above
    format="%(levelname)-7s %(name)s: %(message)s",  # add %(asctime)s for time
    stream=sys.stdout,  # default is stderr; stdout keeps this demo simple
)
logger = logging.getLogger("billing")

rows = ["120.50", "abc", "99"]
total = 0.0
for i, raw in enumerate(rows, start=1):
    logger.debug("row %d raw value %r", i, raw)  # hidden: below INFO
    try:
        total += float(raw)
    except ValueError:
        logger.warning("row %d: %r is not a number, skipped", i, raw)
logger.info("total %.2f from %d rows", total, len(rows))

try:
    1 / 0
except ZeroDivisionError:
    logger.exception("rate calculation failed")  # ERROR + full traceback
```

<details><summary>Output</summary>

```text
WARNING billing: row 2: 'abc' is not a number, skipped
INFO    billing: total 219.50 from 3 rows
ERROR   billing: rate calculation failed
Traceback (most recent call last):
  File "<string>", line 22, in <module>
    1 / 0
    ~~^~~
ZeroDivisionError: division by zero
```

The traceback lines show your file name and line number instead of `<string>`.
</details>

### Logging to a file

`basicConfig(filename="app.log", ...)` sends logs to a file instead. To get
both console and file, add **handlers**:

```python
import logging

handlers = [logging.StreamHandler(), logging.FileHandler("app.log", encoding="utf-8")]
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    handlers=handlers,
)
logging.getLogger("matplotlib").setLevel(logging.WARNING)  # quiet a chatty library
```

On Day 7 you'll switch to **structured** (JSON) logs that log platforms can
search.

> **Practice**
>
> - `p03_import_users.py`: skip bad rows, log a warning for each, keep going.
>   The tests read your log messages with pytest's `caplog` fixture.

---

## 4. Modules, packages and command-line scripts

- A **module** is a `.py` file. `import pricing` runs `pricing.py` once and
  gives you its names as `pricing.some_function`.
- A **package** is a folder of modules with an `__init__.py` file
  (it can be empty). `from shop.pricing import total` reaches into it.

```python
import json  # whole module: json.dumps(...)
from pathlib import Path  # one name
from collections import Counter, defaultdict  # several names
import pandas as pd  # alias (conventional for pandas/numpy)
from shop.pricing import total as order_total  # rename on import
```

Avoid `from module import *`: it hides where names come from.

### How Python finds modules

Python searches the folders in `sys.path`: the folder of the script you ran
(or the current folder with `python -m`), then the standard library, then
installed packages in `.venv`.

**Classic trap:** never name your own file after a module you import. A
`playground/json.py` or `csv.py` shadows the standard library, and you get
confusing errors like *module 'json' has no attribute 'loads'*.

### `if __name__ == "__main__":`

Every module has a `__name__`. It's `"__main__"` when the file is run
directly, and the module's name when it's imported. Use this to make a file
both importable and runnable:

```python
# playground/greeter.py
def greet(name: str) -> str:
    return f"Hello, {name}"


if __name__ == "__main__":  # only when run as a script, not on import
    print(greet("from the command line"))
```

> **Try it**: save the file above as `playground/greeter.py`, then run both:
>
> ```bash
> uv run playground/greeter.py                                    # prints the greeting
> uv run python -c "import sys; sys.path.insert(0, 'playground'); import greeter; print(greeter.greet('import'))"
> ```

### Packages and `python -m`

The project at the end of the day is a package:

```text
project/
└── order_analytics/
    ├── __init__.py      <- marks the folder as a package
    ├── __main__.py      <- runs on `python -m order_analytics`
    ├── loader.py
    ├── cleaning.py
    ├── metrics.py
    ├── report.py
    └── cli.py
```

Modules inside import each other with absolute imports:
`from order_analytics.cleaning import clean_orders`. You run the package
from the folder that **contains** it, with `python -m order_analytics`.

### Command-line arguments with argparse

`argparse` turns `sys.argv` into named values, and gives you `--help` for free.

> **Try it**

```python
import argparse

parser = argparse.ArgumentParser(description="Export invoices.")
parser.add_argument("month", help="month as YYYY-MM")  # positional, required
parser.add_argument("--format", choices=["csv", "json"], default="csv")
parser.add_argument("--limit", type=int, default=100)  # converted to int
parser.add_argument("--dry-run", action="store_true")  # a flag: True if present

# parse_args() reads sys.argv; passing a list makes it testable
args = parser.parse_args(["2026-03", "--limit", "5", "--dry-run"])
print(args.month, args.format, args.limit, args.dry_run)
print(vars(args))
```

<details><summary>Output</summary>

```text
2026-03 csv 5 True
{'month': '2026-03', 'format': 'csv', 'limit': 5, 'dry_run': True}
```
</details>

Note `--dry-run` becomes `args.dry_run`. Try `parser.parse_args(["--help"])`
to see the generated help text.

**Exit codes.** A command-line program reports success with exit code `0` and
failure with non-zero. The pattern used in the project:

```python
def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    ...
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
```

---

## 5. Standard library essentials

Python ships with a large standard library. These are the parts you'll use
all week.

### datetime

| Type | Example | Notes |
|------|---------|-------|
| `date` | `date(2026, 3, 5)` | a calendar day |
| `datetime` | `datetime(2026, 3, 5, 14, 30)` | day + time |
| `timedelta` | `timedelta(days=2, hours=3)` | a duration; add it to dates |
| `ZoneInfo` | `ZoneInfo("Asia/Kolkata")` | time zones (module `zoneinfo`) |

Parsing and formatting use the same codes: `%Y` year, `%m` month, `%d` day,
`%H:%M:%S` time, `%b` short month name. `strptime` = **p**arse,
`strftime` = **f**ormat. For ISO 8601 strings (`2026-03-05T14:30:00+05:30`,
the format of almost every API) use `fromisoformat` / `isoformat`.

> **Try it**

```python
from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo

invoice = date(2026, 1, 31)
due = invoice + timedelta(days=30)
print(due, due.strftime("%d %b %Y"), due.weekday())  # Monday=0 ... Sunday=6

parsed = datetime.strptime("05/03/2026 14:30", "%d/%m/%Y %H:%M")
print(parsed, parsed.isoformat())

ts = datetime.fromisoformat("2026-03-05T14:30:00+05:30")  # timezone-aware
print(ts.tzinfo, ts.astimezone(timezone.utc))
print(ts.astimezone(ZoneInfo("America/New_York")).strftime("%Y-%m-%d %H:%M %Z"))

delivered = datetime(2026, 3, 7, 9, 0)
shipped = datetime(2026, 3, 5, 18, 30)
gap = delivered - shipped  # datetime - datetime = timedelta
print(gap, gap.total_seconds() / 3600, "hours")
```

<details><summary>Output</summary>

```text
2026-03-02 02 Mar 2026 0
2026-03-05 14:30:00 2026-03-05T14:30:00
UTC+05:30 2026-03-05 09:00:00+00:00
2026-03-05 04:00 EST
1 day, 14:30:00 38.5 hours
```
</details>

`from datetime import UTC` is a shorter alias for `timezone.utc` (Python 3.11+).

**Naive vs aware.** A `datetime` without `tzinfo` is *naive*: it doesn't know
which time zone it's in. Mixing naive and aware datetimes raises a
`TypeError`. Rule: store and compare in UTC (`datetime.now(timezone.utc)`),
and convert to local time only for display.

### collections

> **Try it**

```python
from collections import Counter, defaultdict, deque, namedtuple

tickets = ["billing", "bug", "billing", "login", "bug", "billing"]
counts = Counter(tickets)
print(counts.most_common(2), counts["refund"])  # missing keys count as 0

by_team = defaultdict(list)  # missing keys start as []
for ticket, team in [("T1", "core"), ("T2", "payments"), ("T3", "core")]:
    by_team[team].append(ticket)
print(dict(by_team))

recent = deque(maxlen=3)  # keeps only the last 3 items
for event in ["login", "view", "add_to_cart", "checkout"]:
    recent.append(event)
print(list(recent))

Point = namedtuple("Point", ["lat", "lon"])  # a tuple with field names
office = Point(19.07, 72.88)
print(office.lat, office)
```

<details><summary>Output</summary>

```text
[('billing', 3), ('bug', 2)] 0
{'core': ['T1', 'T3'], 'payments': ['T2']}
['view', 'add_to_cart', 'checkout']
19.07 Point(lat=19.07, lon=72.88)
```
</details>

### itertools and friends

> **Try it**

```python
from itertools import batched, chain, islice

print(list(chain([1, 2], [3], [4, 5])))  # join iterables lazily
print(list(islice(range(1_000_000), 3)))  # first n items of any iterable
for batch in batched(["a", "b", "c", "d", "e"], 2):  # Python 3.12+
    print(batch)
```

<details><summary>Output</summary>

```text
[1, 2, 3, 4, 5]
[0, 1, 2]
('a', 'b')
('c', 'd')
('e',)
```
</details>

Also worth knowing: `random` (`random.seed(42)` makes results repeatable),
`os.environ` for environment variables (Day 3), `sys.argv` for raw command-line
arguments, and `time.perf_counter()` for timing code.

> **Practice**
>
> - `p04_add_business_days.py`: date arithmetic that skips weekends and holidays

---

## 6. Files and pathlib

`pathlib.Path` is the modern way to work with paths. It works the same on
macOS, Linux and Windows.

| Need | Code |
|------|------|
| Build a path | `Path("data") / "orders.csv"` (the `/` operator joins parts) |
| Parts of a path | `.name`, `.stem`, `.suffix`, `.parent` |
| Exists? Which kind? | `.exists()`, `.is_file()`, `.is_dir()` |
| Read / write a whole text file | `.read_text(encoding="utf-8")`, `.write_text(text, encoding="utf-8")` |
| Make folders | `.mkdir(parents=True, exist_ok=True)` |
| Find files | `.glob("*.csv")`, `.rglob("*.py")` (recursive) |
| Folder of the current script | `Path(__file__).parent` |

**Always pass `encoding="utf-8"`.** The default depends on the operating
system, and a file that's fine on your Mac can break on a Windows server.

### open() and the `with` statement

For large files, or when you need more control, use `open()`. The `with`
statement closes the file automatically, even if an exception happens (it's
a built-in `try/finally`):

| Mode | Meaning |
|------|---------|
| `"r"` | read text (default) |
| `"w"` | write text, **truncating** any existing file |
| `"a"` | append text |
| `"x"` | create; fail if the file exists |
| add `"b"` | binary (`"rb"`, `"wb"`) for images, PDFs |

> **Try it**

```python
from pathlib import Path

folder = Path("playground") / "logs"
folder.mkdir(parents=True, exist_ok=True)

log_file = folder / "app.log"
log_file.write_text(
    "2026-03-05 10:00:01 INFO started\n"
    "2026-03-05 10:00:07 WARNING slow query\n"
    "2026-03-05 10:01:30 ERROR payment timeout\n",
    encoding="utf-8",
)
with log_file.open("a", encoding="utf-8") as f:  # append one more line
    f.write("2026-03-05 10:02:00 INFO stopped\n")

print(log_file.name, log_file.stem, log_file.suffix, log_file.parent)

with log_file.open(encoding="utf-8") as f:
    for line_no, line in enumerate(f, start=1):  # one line at a time: low memory
        if "ERROR" in line or "WARNING" in line:
            print(line_no, line.rstrip("\n"))  # lines keep their newline

print([p.name for p in folder.glob("*.log")])
print(len(log_file.read_text(encoding="utf-8").splitlines()), "lines")
```

<details><summary>Output</summary>

```text
app.log app .log playground/logs
2 2026-03-05 10:00:07 WARNING slow query
3 2026-03-05 10:01:30 ERROR payment timeout
['app.log']
4 lines
```
</details>

Iterating over a file object reads **one line at a time**, so a 10 GB log
file costs almost no memory. `read_text()` loads everything at once.

> **Practice**
>
> - `p05_log_level_summary.py`: read a log file line by line and summarise it.
>   The tests use pytest's `tmp_path` fixture: a fresh empty folder per test.

---

## 7. CSV

The `csv` module handles quoting, embedded commas and newlines inside fields,
which `line.split(",")` gets wrong.

- `csv.DictReader` gives each row as a dict keyed by the header. Every
  value is a **string**, so convert types yourself.
- `csv.DictWriter` writes dicts back out.
- Open CSV files with `newline=""`. The `csv` module handles line endings
  itself; without it you get blank lines on Windows.

> **Try it**

```python
import csv
from pathlib import Path

path = Path("playground") / "payments.csv"
path.write_text(
    'payment_id,customer,amount,note\n'
    'P1,Asha,120.50,"Refund, partial"\n'
    'P2,Ravi,abc,\n'
    'P3,Meera,75,"Line one\nline two"\n',
    encoding="utf-8",
)

good, bad = [], []
with path.open(newline="", encoding="utf-8") as f:
    for row in csv.DictReader(f):
        try:
            row["amount"] = float(row["amount"])
        except ValueError:
            bad.append(row["payment_id"])
            continue
        good.append(row)

print(good[0])
print(repr(good[1]["note"]), "| bad:", bad)

out = Path("playground") / "payments_clean.csv"
with out.open("w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=["payment_id", "customer", "amount"],
                            extrasaction="ignore")  # drop fields not listed
    writer.writeheader()
    writer.writerows(good)
print(out.read_text(encoding="utf-8"))
```

<details><summary>Output</summary>

```text
{'payment_id': 'P1', 'customer': 'Asha', 'amount': 120.5, 'note': 'Refund, partial'}
'Line one\nline two' | bad: ['P2']
payment_id,customer,amount
P1,Asha,120.5
P3,Meera,75.0

```
</details>

**csv module or pandas?** Use `csv` for streaming row-by-row work,
validation with per-row error handling, or when you want no dependencies.
Use pandas (section 9) for analysis: grouping, joining, aggregating.

> **Practice**
>
> - `p06_clean_contacts_csv.py`: read a messy CSV, normalise it, dedupe by
>   email, and write a clean CSV

---

## 8. JSON

JSON is the language of APIs, config files and LLM structured output.

| JSON | Python |
|------|--------|
| object `{}` | `dict` |
| array `[]` | `list` |
| string | `str` |
| number | `int` / `float` |
| `true` / `false` | `True` / `False` |
| `null` | `None` |

| Function | Direction |
|----------|-----------|
| `json.loads(text)` | JSON string → Python |
| `json.dumps(obj, indent=2)` | Python → JSON string |
| `json.load(f)` / `json.dump(obj, f)` | same, with an open file |

> **Try it**

```python
import json
from datetime import date

payload = '{"order": {"id": 7, "paid": true, "coupon": null, "items": [{"sku": "A", "qty": 2}]}}'
data = json.loads(payload)
print(data["order"]["paid"], data["order"]["coupon"], data["order"]["items"][0]["qty"])

report = {"generated": date(2026, 3, 5), "total": 199.5, "tags": ("q1", "web")}
# date isn't JSON-serialisable; default=str converts anything unknown via str()
print(json.dumps(report, default=str))
print(json.dumps({"city": "Zürich", "ok": True}, ensure_ascii=False, indent=2))

try:
    json.loads("{'single': 'quotes'}")  # invalid JSON: needs double quotes
except json.JSONDecodeError as exc:
    print("bad JSON:", exc.msg, "at position", exc.pos)
```

<details><summary>Output</summary>

```text
True None 2
{"generated": "2026-03-05", "total": 199.5, "tags": ["q1", "web"]}
{
  "city": "Zürich",
  "ok": true
}
bad JSON: Expecting property name enclosed in double quotes at position 1
```
</details>

Tuples become arrays and don't come back as tuples. `json.JSONDecodeError`
is exactly what you'll catch when an LLM returns broken JSON on Day 4.

### JSON Lines

Logs, event streams and LLM fine-tuning or eval datasets often use **JSON
Lines** (`.jsonl`): one JSON object per line. You read it line by line, so
one corrupt line doesn't ruin the whole file:

```python
with path.open(encoding="utf-8") as f:
    events = [json.loads(line) for line in f if line.strip()]
```

> **Practice**
>
> - `p07_flatten_json.py`: flatten nested API JSON into dotted keys (recursion)
> - `p08_jsonl_events.py`: read JSON Lines, parse timestamps, filter and group

---

## 9. pandas

pandas is the standard library for tabular data. Think of a **DataFrame** as
a spreadsheet you program: named columns, each with one data type, and an
index labelling the rows. A single column is a **Series**.

Under the hood each column is a NumPy array, so operations on a whole column
run in fast compiled code. That's **vectorisation**: write
`df["qty"] * df["price"]`, never a Python loop over rows.

> This page targets **pandas 3**. If you read older tutorials, two things
> changed: text columns now get a dedicated `str` dtype (it used to be
> `object`), and **Copy-on-Write** is always on, so chained assignment like
> `df[df.x > 0]["y"] = 1` never modifies `df`. Use `df.loc[mask, "y"] = 1`.

### Creating, loading and inspecting

```python
import pandas as pd

df = pd.read_csv("orders.csv")  # also: read_json, read_parquet, read_excel*
df.head()  # first 5 rows (tail() for the last)
df.shape  # (rows, columns)
df.dtypes  # type of each column
df.info()  # columns, non-null counts, dtypes, memory
df.describe()  # count/mean/std/min/max for numeric columns
```

\* `read_excel` needs an extra package: `uv add openpyxl`.

> **Try it**

```python
import pandas as pd

df = pd.DataFrame(
    {
        "order_id": ["O1", "O2", "O3", "O4", "O5", "O6"],
        "region": ["North", "South", "North", "West", "South", "North"],
        "product": ["Mug", "Lamp", "Lamp", "Mug", "Pen", "Pen"],
        "qty": [2, 1, 3, 5, 10, 4],
        "price": [9.5, 34.0, 34.0, 9.5, 1.2, 1.2],
    }
)
print(df.shape)
print(df.dtypes)
print(df.head(3))
```

<details><summary>Output</summary>

```text
(6, 5)
order_id        str
region          str
product         str
qty           int64
price       float64
dtype: object
  order_id region product  qty  price
0       O1  North     Mug    2    9.5
1       O2  South    Lamp    1   34.0
2       O3  North    Lamp    3   34.0
```

The left-most column (0, 1, 2) is the **index**: row labels.
</details>

### Selecting and filtering

| Need | Code |
|------|------|
| One column (Series) | `df["qty"]` |
| Several columns (DataFrame) | `df[["product", "qty"]]` |
| Rows by condition | `df[df["qty"] > 2]` |
| Combine conditions | `df[(df["qty"] > 2) & (df["region"] == "North")]`: use `&`, `\|`, `~` and parentheses, not `and`/`or` |
| Value in a set | `df[df["region"].isin(["North", "West"])]` |
| Rows + columns by label | `df.loc[row_labels_or_mask, ["col1", "col2"]]` |
| By position | `df.iloc[0]`, `df.iloc[:3, :2]` |
| Readable filter | `df.query("qty > 2 and region == 'North'")` |

### Adding and changing columns

> **Try it** (continue in the same file)

```python
df["revenue"] = df["qty"] * df["price"]  # vectorised: whole column at once
df["big"] = df["revenue"] >= 30
df.loc[df["product"] == "Pen", "price"] = 1.0  # change values where a mask is True

north = df[df["region"] == "North"]
print(north[["order_id", "product", "revenue"]])
print(df.loc[df["big"], "order_id"].tolist())
print(df.sort_values(["region", "revenue"], ascending=[True, False])["order_id"].tolist())
print(df["revenue"].sum(), df["qty"].mean().round(2), df["product"].nunique())
```

<details><summary>Output</summary>

New lines only, after the previous snippet's output:

```text
  order_id product  revenue
0       O1     Mug     19.0
2       O3    Lamp    102.0
5       O6     Pen      4.8
['O2', 'O3', 'O4']
['O3', 'O1', 'O6', 'O2', 'O5', 'O4']
219.3 4.17 3
```

`revenue` was computed before the Pen price changed, so it still uses 1.2.
</details>

### Cleaning messy data

Real exports arrive dirty. The core tools:

| Problem | Tool |
|---------|------|
| Stray spaces, inconsistent case | `df["col"].str.strip().str.lower()` (the `.str` accessor) |
| Numbers stored as text, with junk | `pd.to_numeric(s.str.replace(",", ""), errors="coerce")` → junk becomes `NaN` |
| Dates in a known format | `pd.to_datetime(s, format="%d/%m/%Y", errors="coerce")` → bad ones become `NaT` |
| Missing values | `.isna()`, `.fillna(value)`, `.dropna(subset=[...])` |
| Duplicate rows | `.duplicated()`, `.drop_duplicates(subset=[...], keep="first")` |
| Wrong type | `.astype(int)` once the column is clean |
| Rename columns | `.rename(columns={"old": "new"})` |

`NaN` ("not a number") is pandas' marker for a missing number, and `NaT` for a
missing datetime. Neither is equal to anything, not even itself, so always test
with `.isna()`.

> **Try it**

```python
import pandas as pd

raw = pd.DataFrame(
    {
        "email": [" ASHA@x.com", "ravi@x.com ", "asha@x.com", None, "meera@x.com"],
        "amount": ["1,200.50", "abc", "99", "10", ""],
        "paid_on": ["05/03/2026", "2026-03-06", "07/03/2026", "08/03/2026", "31/02/2026"],
    }
)
clean = raw.assign(
    email=raw["email"].str.strip().str.lower(),
    amount=pd.to_numeric(raw["amount"].str.replace(",", ""), errors="coerce"),
    paid_on=pd.to_datetime(raw["paid_on"], format="%d/%m/%Y", errors="coerce"),
)
print(clean)
print(clean.isna().sum().to_dict())

clean = clean.dropna(subset=["email"]).drop_duplicates(subset=["email"])
clean["amount"] = clean["amount"].fillna(0)
print(clean)
```

<details><summary>Output</summary>

```text
         email  amount    paid_on
0   asha@x.com  1200.5 2026-03-05
1   ravi@x.com     NaN        NaT
2   asha@x.com    99.0 2026-03-07
3          NaN    10.0 2026-03-08
4  meera@x.com     NaN        NaT
{'email': 1, 'amount': 2, 'paid_on': 2}
         email  amount    paid_on
0   asha@x.com  1200.5 2026-03-05
1   ravi@x.com     0.0        NaT
4  meera@x.com     0.0        NaT
```

`2026-03-06` doesn't match `%d/%m/%Y` and `31/02/2026` isn't a real date,
so both become `NaT`. Notice that dropping rows keeps the original index labels
(0, 1, 4). Add `.reset_index(drop=True)` to renumber.
</details>

### Grouping and aggregating

`groupby` is SQL's `GROUP BY`: split rows into groups, apply an aggregate to
each, combine the results.

> **Try it**

```python
import pandas as pd

sales = pd.DataFrame(
    {
        "region": ["North", "South", "North", "West", "South", "North"],
        "category": ["Home", "Home", "Office", "Home", "Office", "Office"],
        "revenue": [19.0, 34.0, 102.0, 47.5, 12.0, 4.8],
        "qty": [2, 1, 3, 5, 10, 4],
    }
)
print(sales.groupby("region")["revenue"].sum().sort_values(ascending=False))

summary = sales.groupby("region").agg(  # "named aggregation"
    orders=("revenue", "size"),
    revenue=("revenue", "sum"),
    avg_qty=("qty", "mean"),
)
print(summary)

print(sales.pivot_table(index="region", columns="category", values="revenue",
                        aggfunc="sum", fill_value=0))
print(sales["category"].value_counts().to_dict())
```

<details><summary>Output</summary>

```text
region
North    125.8
West      47.5
South     46.0
Name: revenue, dtype: float64
        orders  revenue  avg_qty
region
North        3    125.8      3.0
South        2     46.0      5.5
West         1     47.5      5.0
category  Home  Office
region
North     19.0   106.8
South     34.0    12.0
West      47.5     0.0
{'Home': 3, 'Office': 3}
```
</details>

`groupby(...).agg(...)` returns the group keys as the index. Add
`as_index=False`, or call `.reset_index()`, to get them back as a normal column.

### Joining tables

`merge` is SQL's `JOIN`:

> **Try it**

```python
import pandas as pd

orders = pd.DataFrame({"order_id": ["O1", "O2", "O3"], "sku": ["A", "B", "Z"], "qty": [2, 1, 4]})
products = pd.DataFrame({"sku": ["A", "B"], "name": ["Mug", "Lamp"], "price": [9.5, 34.0]})

joined = orders.merge(products, on="sku", how="left", indicator=True)
print(joined)
print(joined.loc[joined["_merge"] == "left_only", "order_id"].tolist())
print(orders.merge(products, on="sku", how="inner")["order_id"].tolist())
```

<details><summary>Output</summary>

```text
  order_id sku  qty  name  price     _merge
0       O1   A    2   Mug    9.5       both
1       O2   B    1  Lamp   34.0       both
2       O3   Z    4   NaN    NaN  left_only
['O3']
['O1', 'O2']
```
</details>

| `how=` | Keeps |
|--------|-------|
| `"inner"` | only rows with a match on both sides (default) |
| `"left"` | every left row; missing right values become NaN |
| `"right"` / `"outer"` | every right row / every row from both |

`indicator=True` adds a `_merge` column telling you where each row came
from. It's the easiest way to find orphans (orders for unknown products). Add
`validate="many_to_one"` to make pandas raise an error if the right table
unexpectedly has duplicate keys.

### Dates, apply and exporting

- The `.dt` accessor works on datetime columns: `s.dt.year`, `s.dt.month`,
  `s.dt.day_name()`, `s.dt.strftime("%Y-%m")`, `s.dt.to_period("M")`.
- `.apply(fn)` runs a Python function on each value. It's flexible but slow,
  so reach for vectorised operations first.
- Export: `df.to_csv("out.csv", index=False)`,
  `df.to_json("out.json", orient="records", indent=2)`,
  `df.to_dict(orient="records")` (a list of dicts, handy for APIs and JSON).

> **Practice**
>
> - `p09_pandas_clean_orders.py`: clean a messy orders table
> - `p10_pandas_sales_report.py`: join, group, rank and reshape

---

## 10. Charts with matplotlib

One chart type goes a long way in reports. Since we're writing scripts, not
notebooks, charts are **saved to files**:

```python
import matplotlib

matplotlib.use("Agg")  # render to files; no window needed
import matplotlib.pyplot as plt
import pandas as pd

monthly = pd.Series([2275.1, 3189.6, 3265.4, 4316.5], index=["Jan", "Feb", "Mar", "Apr"])

fig, ax = plt.subplots(figsize=(8, 4))  # one figure, one set of axes
ax.bar(monthly.index, monthly.values, color="#4C72B0")
ax.set_title("Revenue by month")
ax.set_ylabel("Revenue")
for x, y in zip(monthly.index, monthly.values, strict=True):
    ax.annotate(f"{y:,.0f}", (x, y), ha="center", va="bottom")  # value labels
fig.tight_layout()
fig.savefig("playground/revenue.png", dpi=120)
plt.close(fig)  # free memory, which matters in loops and servers
```

> **Try it**: run it and open `playground/revenue.png`. Then switch to a
> line chart (`ax.plot(...)`) or horizontal bars (`ax.barh(...)`).

pandas can also plot directly: `monthly.plot(kind="bar", ax=ax)`.

---

## 11. Testing with pytest

You've been running tests since Day 1. Now you write them. A test is a
function named `test_*` in a file named `test_*.py` that `assert`s something.
pytest finds them, runs them, and when an `assert` fails it shows the actual
values.

```bash
uv run pytest                           # all tests under the current folder
uv run pytest path/to/test_file.py      # one file
uv run pytest -k "refund"               # tests whose name matches
uv run pytest -x                        # stop at the first failure
uv run pytest -v                        # one line per test
```

### Arrange, act, assert

```python
def apply_discount(price: float, pct: float) -> float:
    if not 0 <= pct <= 100:
        raise ValueError("pct must be between 0 and 100")
    return round(price * (1 - pct / 100), 2)


def test_apply_discount_basic():
    price, pct = 200.0, 15  # arrange
    result = apply_discount(price, pct)  # act
    assert result == 170.0  # assert
```

### The tools you'll use every day

```python
import pytest


# parametrize: one test function, many cases (each reported separately)
@pytest.mark.parametrize(
    ("price", "pct", "expected"),
    [(100, 0, 100), (100, 100, 0), (19.99, 10, 17.99)],
)
def test_apply_discount_cases(price, pct, expected):
    assert apply_discount(price, pct) == expected


# pytest.raises: check that an error IS raised (match= checks the message)
def test_apply_discount_rejects_bad_pct():
    with pytest.raises(ValueError, match="between 0 and 100"):
        apply_discount(100, 120)


# pytest.approx: compare floats without rounding headaches
def test_float_maths():
    assert 0.1 + 0.2 == pytest.approx(0.3)


# fixtures: reusable setup, injected by parameter name
@pytest.fixture
def sample_orders():
    return [{"id": 1, "total": 50.0}, {"id": 2, "total": 70.0}]


def test_total_of_orders(sample_orders):
    assert sum(o["total"] for o in sample_orders) == 120.0
```

### Built-in fixtures

| Fixture | Gives you |
|---------|-----------|
| `tmp_path` | a fresh, empty temporary folder (`Path`) for each test: perfect for file code |
| `caplog` | captured log records: `caplog.text`, `caplog.records` |
| `capsys` | captured `print` output: `capsys.readouterr().out` |
| `monkeypatch` | temporarily replace attributes, env vars, dict items. Undone after the test |

```python
import logging


def save_report(folder, text):
    path = folder / "report.txt"
    path.write_text(text, encoding="utf-8")
    logging.getLogger("reports").info("saved %s", path.name)
    return path


def test_save_report(tmp_path, caplog):
    with caplog.at_level(logging.INFO):
        path = save_report(tmp_path, "hello")
    assert path.read_text(encoding="utf-8") == "hello"
    assert "saved report.txt" in caplog.text


def test_reads_env(monkeypatch):
    monkeypatch.setenv("REGION", "eu-west-1")  # only for this test
    import os

    assert os.environ["REGION"] == "eu-west-1"
```

### Fakes and mocks

Code that calls the network, the clock or an LLM is slow, flaky and costs
money in tests. Replace those dependencies:

1. **Pass dependencies in** (simplest, and the best design): a function that
   takes `fetch_rate` as a parameter can be given a fake in tests.
2. **`monkeypatch.setattr(module, "name", fake)`** when you can't change the
   signature.
3. **`unittest.mock.Mock`** records how it was called, so you can assert on calls.

```python
from unittest.mock import Mock


def convert(amount: float, currency: str, fetch_rate) -> float:
    return round(amount * fetch_rate("USD", currency), 2)


def test_convert_uses_rate():
    fake_rate = Mock(return_value=83.0)  # behaves like a function returning 83.0
    assert convert(10, "INR", fetch_rate=fake_rate) == 830.0
    fake_rate.assert_called_once_with("USD", "INR")


def test_convert_propagates_errors():
    failing = Mock(side_effect=TimeoutError("rate service down"))
    with pytest.raises(TimeoutError):
        convert(10, "INR", fetch_rate=failing)
```

You'll use exactly this on Day 4 to test LLM code without calling an LLM.

### Where tests live

In real projects tests sit in a `tests/` folder next to the package
(`tests/test_cleaning.py` tests `cleaning.py`). The project in section 12 is
laid out that way. Practice files keep each problem and its tests in one file
for convenience.

**Good tests** are fast, independent (no shared state, no order dependence),
deterministic (no real network, clock or randomness), and check behaviour
through public functions rather than internals. Write them **with** the code,
not after. When you fix a bug, first add a test that reproduces it.

> **Try it**: save the discount examples above (function and tests) as
> `playground/test_discount.py` and run `uv run pytest playground/test_discount.py -v`.
> Then break `apply_discount` on purpose and watch the output.

> **Practice**
>
> - `p11_write_the_tests.py`: the function is written; **you write the tests**.
>   Then prove they're good by flipping a switch that swaps in a buggy version.
>   Good tests must go red.

---

## 12. Project: Order Analytics CLI

Time to combine the day. In `project/` you'll find the skeleton of a small,
real-world program:

```text
uv run python -m order_analytics ../data/orders_messy.csv \
    --products ../data/products.csv --customers ../data/customers.csv --out ../output
```

It reads the messy orders export, validates and cleans every row (logging and
saving the rejects), joins product and customer data, computes revenue, profit,
margin, top products and monthly trends, and writes `summary.json`, CSVs and a
chart.

Every function is stubbed, with its rules in the docstring, and a test suite
of **33 tests** tells you when you're done. Read [project/README.md](project/README.md)
for the steps, then work module by module:

```bash
uv run pytest day2_working_with_data/project/tests/test_cleaning.py   # start here
uv run pytest day2_working_with_data/project                          # everything
```

The reference implementation is in `solutions/project/`.

---

## 13. Day 2 checklist

- [ ] Write `try/except/else/finally` that catches only what you expect
- [ ] Define a custom exception hierarchy and raise with `from`
- [ ] Collect all validation errors before raising
- [ ] Set up logging in `main()` only; use `getLogger(__name__)` everywhere else
- [ ] Explain `if __name__ == "__main__"`, packages and `python -m`
- [ ] Build a CLI with `argparse` and return proper exit codes
- [ ] Parse and format dates; explain naive vs aware datetimes
- [ ] Use `Counter`, `defaultdict` and `pathlib` without looking them up
- [ ] Read and write CSV and JSON correctly (`newline=""`, `encoding="utf-8"`)
- [ ] Clean, filter, group, merge and export data with pandas, vectorised
- [ ] Save a matplotlib chart to a file
- [ ] Write tests with parametrize, fixtures, `tmp_path`, `caplog`, `pytest.raises` and `Mock`
- [ ] All 11 practice files pass, and the project's 33 tests are green
