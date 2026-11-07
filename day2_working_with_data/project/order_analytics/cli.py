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
    raise NotImplementedError


def main(argv: list[str] | None = None) -> int:
    """Run the whole pipeline. Returns an exit code: 0 = success, 1 = error.

    1. parse args (argv=None means "use sys.argv"), configure logging
    2. read the three CSVs as text; on DataFileError log it and return 1
    3. clean_orders -> enrich -> summarise(top_n=args.top)
    4. rejected rows = cleaning rejects + unmatched rows;
       add summary["rejected_rows"] = their count
    5. write_reports(...) and log a one-line "Done" message
    """
    raise NotImplementedError
