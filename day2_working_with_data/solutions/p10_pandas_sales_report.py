"""P10 - Sales Report with pandas  [Medium]  - SOLUTION

Original problem (not from LeetCode).

Build three report tables from orders and products.

orders:   order_id, order_date (datetime), sku, qty (int)
products: sku, name, category, price (float)

sales_report(orders, products, top_n=3) returns a dict of DataFrames:

  "by_category"   columns: category, orders, units, revenue
                  one row per category; orders = number of order rows,
                  units = sum of qty, revenue = sum of qty * price (rounded to 2);
                  sorted by revenue, highest first; index 0..n-1
  "top_products"  columns: name, revenue. The top_n products by revenue,
                  highest first, ties broken by name A-Z; index 0..n-1
  "monthly"       a pivot table: index = month as "YYYY-MM" strings,
                  columns = categories, values = revenue, missing combos = 0.0

Orders for SKUs not in products are ignored (inner join).

Concepts: merge, vectorised columns, groupby + named aggregation,
          sort_values with ties, head, .dt.strftime, pivot_table.

Run the tests:
    uv run pytest day2_working_with_data/solutions/p10_pandas_sales_report.py
"""

import pandas as pd
import pytest


def sales_report(
    orders: pd.DataFrame, products: pd.DataFrame, top_n: int = 3
) -> dict[str, pd.DataFrame]:
    df = orders.merge(products, on="sku", how="inner")
    df["revenue"] = df["qty"] * df["price"]

    by_category = (
        df.groupby("category", as_index=False)
        .agg(
            orders=("order_id", "size"),
            units=("qty", "sum"),
            revenue=("revenue", "sum"),
        )
        .sort_values("revenue", ascending=False)
        .reset_index(drop=True)
    )
    by_category["revenue"] = by_category["revenue"].round(2)

    top_products = (
        df.groupby("name", as_index=False)["revenue"]
        .sum()
        .sort_values(["revenue", "name"], ascending=[False, True])
        .head(top_n)
        .reset_index(drop=True)
    )

    df["month"] = df["order_date"].dt.strftime("%Y-%m")
    monthly = df.pivot_table(
        index="month",
        columns="category",
        values="revenue",
        aggfunc="sum",
        fill_value=0.0,
    )
    return {
        "by_category": by_category,
        "top_products": top_products,
        "monthly": monthly,
    }


# --- Tests: don't edit below this line ---------------------------------------


@pytest.fixture
def data():
    orders = pd.DataFrame(
        {
            "order_id": ["O1", "O2", "O3", "O4", "O5", "O6"],
            "order_date": pd.to_datetime(
                [
                    "2026-01-05",
                    "2026-01-20",
                    "2026-02-02",
                    "2026-02-10",
                    "2026-02-11",
                    "2026-02-12",
                ]
            ),
            "sku": ["MUG", "LAMP", "MUG", "PEN", "LAMP", "GHOST"],
            "qty": [2, 1, 4, 10, 1, 3],
        }
    )
    products = pd.DataFrame(
        {
            "sku": ["MUG", "LAMP", "PEN"],
            "name": ["Mug", "Desk Lamp", "Gel Pen"],
            "category": ["Home", "Home", "Office"],
            "price": [9.5, 34.0, 1.15],
        }
    )
    return orders, products


def test_by_category(data):
    report = sales_report(*data)
    assert report["by_category"].to_dict(orient="records") == [
        {"category": "Home", "orders": 4, "units": 8, "revenue": 125.0},
        {"category": "Office", "orders": 1, "units": 10, "revenue": 11.5},
    ]


def test_top_products(data):
    report = sales_report(*data, top_n=2)
    assert report["top_products"].to_dict(orient="records") == [
        {"name": "Desk Lamp", "revenue": 68.0},
        {"name": "Mug", "revenue": 57.0},
    ]


def test_top_products_tie_break():
    orders = pd.DataFrame(
        {
            "order_id": ["O1", "O2"],
            "order_date": pd.to_datetime(["2026-01-01"] * 2),
            "sku": ["B", "A"],
            "qty": [1, 1],
        }
    )
    products = pd.DataFrame(
        {
            "sku": ["A", "B"],
            "name": ["Apple", "Banana"],
            "category": ["F", "F"],
            "price": [2.0, 2.0],
        }
    )
    names = sales_report(orders, products)["top_products"]["name"].tolist()
    assert names == ["Apple", "Banana"]


def test_monthly_pivot(data):
    monthly = sales_report(*data)["monthly"]
    assert list(monthly.index) == ["2026-01", "2026-02"]
    assert monthly.loc["2026-01", "Home"] == pytest.approx(53.0)
    assert monthly.loc["2026-01", "Office"] == 0.0
    assert monthly.loc["2026-02", "Home"] == pytest.approx(72.0)
    assert monthly.loc["2026-02", "Office"] == pytest.approx(11.5)
