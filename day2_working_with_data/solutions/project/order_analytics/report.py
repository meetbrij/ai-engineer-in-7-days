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
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    written = []

    path = out / "summary.json"
    path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    written.append(path)

    path = out / "clean_orders.csv"
    enriched.to_csv(path, index=False, date_format="%Y-%m-%d")
    written.append(path)

    path = out / "rejected_rows.csv"
    rejected.to_csv(path, index=False)
    written.append(path)

    path = out / "top_products.csv"
    pd.DataFrame(summary["top_products"]).to_csv(path, index=False)
    written.append(path)

    path = out / "monthly_revenue.png"
    months = list(summary["monthly_revenue"])
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.bar(months, list(summary["monthly_revenue"].values()))
    ax.set_title("Revenue by month (delivered + shipped)")
    ax.set_ylabel("Revenue")
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)
    written.append(path)

    for p in written:
        logger.info("Wrote %s", p)
    return written
