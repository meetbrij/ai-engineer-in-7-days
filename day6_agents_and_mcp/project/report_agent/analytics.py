"""Sales analytics over data/sales.csv (given: you don't need to change this).

These are the functions the analyst agent uses, through the MCP server.
Every function returns plain JSON-friendly data (dicts, lists, rounded
floats) and raises AnalyticsError with a helpful message for bad input.
"""

from pathlib import Path

import pandas as pd

DIMENSIONS = ("region", "category", "channel", "product")


class AnalyticsError(ValueError):
    """Bad input, e.g. an unknown month or region. The message says what's valid."""


def load_sales(path: Path | str) -> pd.DataFrame:
    df = pd.read_csv(path, parse_dates=["date"])
    df["revenue"] = df["units"] * df["unit_price"]
    df["month"] = df["date"].dt.strftime("%Y-%m")
    return df


def _filter(
    df: pd.DataFrame, month: str | None = None, region: str | None = None
) -> pd.DataFrame:
    if month is not None:
        months = sorted(df["month"].unique())
        if month not in months:
            raise AnalyticsError(
                f"no data for month {month!r}; use YYYY-MM, one of: {', '.join(months)}"
            )
        df = df[df["month"] == month]
    if region is not None:
        regions = sorted(df["region"].unique())
        if region not in regions:
            raise AnalyticsError(
                f"unknown region {region!r}; one of: {', '.join(regions)}"
            )
        df = df[df["region"] == region]
    return df


def revenue_by(
    df: pd.DataFrame, dimension: str, month: str | None = None
) -> list[dict]:
    """Revenue, units, orders and share of revenue per value of `dimension`,
    highest revenue first."""
    if dimension not in DIMENSIONS:
        raise AnalyticsError(
            f"unknown dimension {dimension!r}; one of: {', '.join(DIMENSIONS)}"
        )
    data = _filter(df, month=month)
    total = data["revenue"].sum()
    grouped = (
        data.groupby(dimension)
        .agg(
            revenue=("revenue", "sum"),
            units=("units", "sum"),
            orders=("order_id", "count"),
        )
        .sort_values(["revenue", "orders"], ascending=False)
    )
    return [
        {
            dimension: str(key),
            "revenue": round(float(row.revenue), 2),
            "units": int(row.units),
            "orders": int(row.orders),
            "share_pct": round(float(row.revenue / total * 100), 1),
        }
        for key, row in grouped.iterrows()
    ]


def monthly_revenue(df: pd.DataFrame, region: str | None = None) -> list[dict]:
    """Revenue and orders per month, oldest first, with the % change from the
    previous month (None for the first month)."""
    data = _filter(df, region=region)
    grouped = data.groupby("month").agg(
        revenue=("revenue", "sum"), orders=("order_id", "count")
    )
    rows, previous = [], None
    for month, row in grouped.iterrows():
        revenue = round(float(row.revenue), 2)
        change = None if previous is None else round((revenue / previous - 1) * 100, 1)
        rows.append(
            {
                "month": month,
                "revenue": revenue,
                "orders": int(row.orders),
                "change_pct": change,
            }
        )
        previous = revenue
    return rows


def top_products(
    df: pd.DataFrame, n: int = 5, month: str | None = None, region: str | None = None
) -> list[dict]:
    """The n best-selling products by revenue."""
    if n < 1:
        raise AnalyticsError("n must be at least 1")
    rows = revenue_by(_filter(df, month=month, region=region), "product")
    return [{"rank": i, **row} for i, row in enumerate(rows[:n], start=1)]


def dataset_summary(df: pd.DataFrame) -> dict:
    """What the data covers: date range, months, regions, categories, totals."""
    return {
        "orders": int(len(df)),
        "date_from": df["date"].min().date().isoformat(),
        "date_to": df["date"].max().date().isoformat(),
        "months": sorted(df["month"].unique()),
        "regions": sorted(df["region"].unique()),
        "categories": sorted(df["category"].unique()),
        "channels": sorted(df["channel"].unique()),
        "total_revenue": round(float(df["revenue"].sum()), 2),
    }
