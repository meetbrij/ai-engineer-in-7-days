# Project: Order Analytics CLI

An online store exports its orders as a CSV every night. The export is messy.
Your job is a command-line tool that cleans it, rejects (and explains) the bad
rows, joins product and customer data, and produces a report the business can
use.

It uses everything from Day 2: exceptions, logging, modules and packages,
argparse, CSV, JSON, pandas, matplotlib and pytest.

## What you start with

```text
project/
├── README.md               <- this file
├── conftest.py             <- pytest setup (makes `order_analytics` importable)
├── order_analytics/
│   ├── __init__.py         <- done
│   ├── __main__.py         <- done: lets you run `python -m order_analytics`
│   ├── loader.py           <- read_csv_as_text
│   ├── cleaning.py         <- parse_order_date, parse_amount, parse_quantity,
│   │                          clean_row, clean_orders
│   ├── metrics.py          <- enrich, summarise
│   ├── report.py           <- write_reports
│   └── cli.py              <- build_parser, main
└── tests/                  <- 33 tests: your definition of done
    ├── test_cleaning.py
    ├── test_metrics.py
    └── test_pipeline.py
```

Every function exists with its signature and a docstring that states the
rules. The body is `raise NotImplementedError`. Imports you'll need are
already at the top of each module.

The input data is in `../data/`: `orders_messy.csv`, `products.csv`,
`customers.csv`.

## Suggested order

Work bottom-up, running each test file until it's green:

| Step | Module | Run |
|------|--------|-----|
| 1 | `loader.py` | `uv run pytest day2_working_with_data/project/tests/test_pipeline.py -k read_csv` |
| 2 | `cleaning.py`: the three `parse_*` helpers, then `clean_row`, then `clean_orders` | `uv run pytest day2_working_with_data/project/tests/test_cleaning.py` |
| 3 | `metrics.py`: `enrich`, then `summarise` | `uv run pytest day2_working_with_data/project/tests/test_metrics.py` |
| 4 | `report.py` | (tested end-to-end in step 5) |
| 5 | `cli.py`: `build_parser`, then `main` | `uv run pytest day2_working_with_data/project` |

## The rules in brief

**Reading.** Read every CSV with all columns as text (`dtype=str`) and empty
cells as `""` (`keep_default_na=False`), so pandas never guesses types for
you. Raise `DataFileError` for a missing file.

**Cleaning.** Drop exact duplicate rows first. Then validate each row
(`clean_row`) and normalise it. Rejected rows keep their raw values plus a
`reason`, and each rejection is logged as a WARNING. Accepted dates may be
`2026-03-05`, `05/03/2026` or `2026-03-05T10:15:00`; `31/02/2026` is
invalid.

**Enriching.** Left-join products (on `sku`) and customers (on
`customer_id`). Rows with no match go to an `unmatched` table (`unknown sku`
/ `unknown customer`). Add `revenue`, `cost` and `profit` columns.

**Summarising.** Only `delivered` and `shipped` orders count towards money
metrics; `status_counts` covers every status. See the `summarise` docstring
for the exact keys.

**Reporting.** Write `summary.json`, `clean_orders.csv`, `rejected_rows.csv`
(cleaning rejects + unmatched), `top_products.csv` and
`monthly_revenue.png` into the output folder.

**CLI.** `main(argv)` returns `0` on success and `1` if an input file is
missing. Logging is configured in `main()` only.

## Run it

From the `project/` folder (so Python can find the `order_analytics` package):

```bash
cd day2_working_with_data/project
uv run python -m order_analytics ../data/orders_messy.csv \
    --products ../data/products.csv --customers ../data/customers.csv \
    --out ../output
uv run python -m order_analytics --help
```

When everything works, the last log line looks like:

```text
... INFO    order_analytics: Done: 209 orders, revenue 17970.90, 12 rows rejected
```

Open `../output/monthly_revenue.png` and `../output/summary.json` to look at
your report. `output/` is git-ignored.

## Stretch goals

- Add `--since YYYY-MM-DD` to only count orders on or after a date.
- Add `revenue_by_customer` (top 5 customers) to the summary.
- Write `summary.md`: a short human-readable report built from the summary dict.
- Add your own tests for each of the above.

The reference implementation is in `../solutions/project/`.
