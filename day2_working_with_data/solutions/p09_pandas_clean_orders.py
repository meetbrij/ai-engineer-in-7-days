"""P09 - Clean Orders with pandas  [Medium]  - SOLUTION

Original problem (not from LeetCode).

Clean a raw orders DataFrame (all columns are text, as exported):
    order_id, customer, order_date, amount, status

clean_orders(raw) returns a NEW DataFrame (don't modify raw) where:
  customer    stripped, title-case                         " asha MEHTA" -> "Asha Mehta"
  status      stripped, lower-case
  amount      a float: remove "," then pd.to_numeric(..., errors="coerce")
  order_date  a datetime: pd.to_datetime(..., format="%Y-%m-%d", errors="coerce")
then:
  - drop rows whose amount or order_date is missing (NaN / NaT)
  - drop rows whose amount <= 0
  - drop rows whose status is "test"
  - drop duplicate order_ids, keeping the first occurrence
  - sort by order_date, then order_id; renumber the index from 0
  - columns stay in the original order

Write it with vectorised pandas operations (the .str accessor, boolean masks),
not a loop over rows.

Concepts: .str methods, to_numeric / to_datetime with errors="coerce",
          dropna, boolean masks, drop_duplicates, sort_values, reset_index.

Run the tests:
    uv run pytest day2_working_with_data/solutions/p09_pandas_clean_orders.py
"""

import pandas as pd
import pytest


def clean_orders(raw: pd.DataFrame) -> pd.DataFrame:
    df = raw.assign(
        customer=raw["customer"].str.strip().str.title(),
        status=raw["status"].str.strip().str.lower(),
        amount=pd.to_numeric(raw["amount"].str.replace(",", ""), errors="coerce"),
        order_date=pd.to_datetime(
            raw["order_date"], format="%Y-%m-%d", errors="coerce"
        ),
    )  # assign() returns a new DataFrame, so `raw` is untouched
    df = df.dropna(subset=["amount", "order_date"])
    df = df[(df["amount"] > 0) & (df["status"] != "test")]
    df = df.drop_duplicates(subset=["order_id"], keep="first")
    return df.sort_values(["order_date", "order_id"]).reset_index(drop=True)


# --- Tests: don't edit below this line ---------------------------------------


@pytest.fixture
def raw():
    return pd.DataFrame(
        {
            "order_id": ["O5", "O1", "O2", "O3", "O4", "O1", "O6", "O7", "O8"],
            "customer": [
                " asha MEHTA",
                "ravi",
                "meera ",
                "john",
                "li",
                "ravi",
                "x",
                "farah",
                "zoe",
            ],
            "order_date": [
                "2026-03-02",
                "2026-03-01",
                "2026-03-01",
                "01/03/2026",
                "2026-03-03",
                "2026-03-09",
                "2026-03-04",
                "2026-03-02",
                "",
            ],
            "amount": ["1,250.00", "99.5", "abc", "10", "0", "500", "20", "45", "15"],
            "status": [
                " Delivered",
                "SHIPPED",
                "delivered",
                "delivered",
                "delivered",
                "delivered",
                "TEST ",
                "delivered",
                "delivered",
            ],
        }
    )


def test_rows_kept_and_order(raw):
    result = clean_orders(raw)
    assert result["order_id"].tolist() == ["O1", "O5", "O7"]
    assert list(result.index) == [0, 1, 2]


def test_values_are_cleaned(raw):
    result = clean_orders(raw)
    assert result["customer"].tolist() == ["Ravi", "Asha Mehta", "Farah"]
    assert result["status"].tolist() == ["shipped", "delivered", "delivered"]
    assert result["amount"].tolist() == [99.5, 1250.0, 45.0]
    assert result["order_date"].dt.strftime("%Y-%m-%d").tolist() == [
        "2026-03-01",
        "2026-03-02",
        "2026-03-02",
    ]


def test_types_and_columns(raw):
    result = clean_orders(raw)
    assert list(result.columns) == list(raw.columns)
    assert pd.api.types.is_float_dtype(result["amount"])
    assert pd.api.types.is_datetime64_any_dtype(result["order_date"])


def test_input_not_modified(raw):
    before = raw.copy()
    clean_orders(raw)
    pd.testing.assert_frame_equal(raw, before)
