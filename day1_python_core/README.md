# Day 1 — Python Core

Goal: write clean, idiomatic Python fast enough to build the data, API and
agent code for the rest of the week.

| # | Topic | Folder | Status |
|---|-------|--------|--------|
| 1 | Basics | [01_basics](01_basics/) | Ready |
| 2 | Control flow | [02_control_flow](02_control_flow/) | Ready |
| 3 | Data structures | [03_data_structures](03_data_structures/) | Ready |
| 4 | Functions | `04_functions` | Next |
| 5 | Classes | `05_classes` | |

## Working through a topic

1. Read the folder's `README.md` (the theory).
2. Open `ex01_*.py`. Read PART 1, then run it:
   `uv run day1_python_core/<folder>/ex01_<name>.py`
3. Do PART 2: replace each `None` placeholder with your code. Re-run until
   every line in the scorecard says `PASS`.
4. Run `uv run ruff check .` and `uv run ruff format .` before committing.

## A note on the `check()` helper

Practice sections use a small helper called `check()` to print
PASS / FAIL / TODO. It's a function, which we only cover properly in
Topic 4. For now, treat it as a tool: `check(label, your_answer, expected)`.
