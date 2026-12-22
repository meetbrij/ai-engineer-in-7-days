"""analytics.py is given, so these tests pass from the start. Read them to
learn what the agent's tools return."""

from pathlib import Path

import pytest

from report_agent import analytics

DATA = Path(__file__).resolve().parent.parent / "data" / "sales.csv"


@pytest.fixture(scope="module")
def df():
    return analytics.load_sales(DATA)


def test_summary(df):
    summary = analytics.dataset_summary(df)
    assert summary["orders"] == 371
    assert summary["total_revenue"] == 44404.0
    assert summary["months"][0] == "2026-07"
    assert summary["months"][-1] == "2026-12"
    assert summary["regions"] == ["East", "North", "South", "West"]


def test_revenue_by_region(df):
    rows = analytics.revenue_by(df, "region")
    assert rows[0] == {
        "region": "West",
        "revenue": 14082.0,
        "units": 286,
        "orders": 115,
        "share_pct": 31.7,
    }
    assert [r["region"] for r in rows] == ["West", "North", "South", "East"]


def test_monthly_revenue(df):
    rows = analytics.monthly_revenue(df, region="South")
    assert rows[0] == {
        "month": "2026-07",
        "revenue": 1057.0,
        "orders": 7,
        "change_pct": None,
    }
    assert rows[-1]["change_pct"] == -10.2


def test_top_products(df):
    rows = analytics.top_products(df, 2, month="2026-12")
    assert [(r["rank"], r["product"], r["revenue"]) for r in rows] == [
        (1, "Smart watch", 2451.0),
        (2, "Running shoes", 1958.0),
    ]


@pytest.mark.parametrize(
    ("call", "message"),
    [
        (lambda df: analytics.revenue_by(df, "colour"), "unknown dimension"),
        (
            lambda df: analytics.revenue_by(df, "region", month="2026-13"),
            "no data for month",
        ),
        (lambda df: analytics.monthly_revenue(df, region="Mars"), "unknown region"),
        (lambda df: analytics.top_products(df, 0), "at least 1"),
    ],
)
def test_errors(df, call, message):
    with pytest.raises(analytics.AnalyticsError, match=message):
        call(df)
