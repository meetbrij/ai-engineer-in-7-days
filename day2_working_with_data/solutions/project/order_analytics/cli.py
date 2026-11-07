"""Command-line entry point: python -m order_analytics orders.csv --out reports/"""

import argparse
import logging
from pathlib import Path

import pandas as pd

from order_analytics.cleaning import clean_orders
from order_analytics.loader import DataFileError, read_csv_as_text
from order_analytics.metrics import enrich, summarise
from order_analytics.report import write_reports

logger = logging.getLogger("order_analytics")


def build_parser() -> argparse.ArgumentParser:
    """Arguments:
    orders            positional, path to the raw orders CSV
    --products PATH   required
    --customers PATH  required
    --out DIR         default "reports"
    --top N           default 5
    --log-level       one of DEBUG/INFO/WARNING/ERROR, default INFO
    """
    parser = argparse.ArgumentParser(
        prog="order_analytics", description="Clean an orders export and report on it."
    )
    parser.add_argument("orders", type=Path, help="raw orders CSV")
    parser.add_argument("--products", type=Path, required=True, help="products CSV")
    parser.add_argument("--customers", type=Path, required=True, help="customers CSV")
    parser.add_argument("--out", type=Path, default=Path("reports"), help="output dir")
    parser.add_argument("--top", type=int, default=5, help="how many top products")
    parser.add_argument(
        "--log-level", default="INFO", choices=["DEBUG", "INFO", "WARNING", "ERROR"]
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    """Run the whole pipeline. Returns an exit code: 0 = success, 1 = error.

    1. parse args (argv=None means "use sys.argv"), configure logging
    2. read the three CSVs as text; on DataFileError log it and return 1
    3. clean_orders -> enrich -> summarise(top_n=args.top)
    4. rejected rows = cleaning rejects + unmatched rows;
       add summary["rejected_rows"] = their count
    5. write_reports(...) and log a one-line "Done" message
    """
    args = build_parser().parse_args(argv)
    logging.basicConfig(
        level=args.log_level, format="%(asctime)s %(levelname)-7s %(name)s: %(message)s"
    )
    logging.getLogger("matplotlib").setLevel(logging.WARNING)  # quiet a chatty lib
    try:
        raw = read_csv_as_text(args.orders)
        products = read_csv_as_text(args.products)
        customers = read_csv_as_text(args.customers)
    except DataFileError as exc:
        logger.error("%s", exc)
        return 1

    clean, rejected = clean_orders(raw)
    enriched, unmatched = enrich(clean, products, customers)
    all_rejected = pd.concat([rejected, unmatched.astype(str)], ignore_index=True)
    summary = summarise(enriched, top_n=args.top)
    summary["rejected_rows"] = len(all_rejected)
    write_reports(summary, enriched, all_rejected, args.out)
    logger.info(
        "Done: %d orders, revenue %.2f, %d rows rejected",
        summary["orders"],
        summary["revenue"],
        summary["rejected_rows"],
    )
    return 0
