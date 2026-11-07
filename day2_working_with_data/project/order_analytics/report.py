"""Writing the outputs: JSON summary, CSVs and a chart."""

import json
import logging
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # draw to files, no window needed
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

logger = logging.getLogger(__name__)


def write_reports(
    summary: dict, enriched: pd.DataFrame, rejected: pd.DataFrame, out_dir: str | Path
) -> list[Path]:
    """Write all report files into out_dir (created if needed).

    Files: summary.json, clean_orders.csv, rejected_rows.csv,
           top_products.csv, monthly_revenue.png
    Returns the list of paths written.
    """
    raise NotImplementedError
