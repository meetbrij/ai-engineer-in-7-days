import logging
from datetime import date

import pandas as pd
import pytest

from order_analytics.cleaning import (
    clean_orders,
    clean_row,
    parse_amount,
    parse_order_date,
    parse_quantity,
)


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("2026-03-05", date(2026, 3, 5)),
        ("05/03/2026", date(2026, 3, 5)),
        ("2026-03-05T10:15:00", date(2026, 3, 5)),
        (" 2026-03-05 ", date(2026, 3, 5)),
        ("", None),
        ("31/02/2026", None),
        ("yesterday", None),
    ],
)
def test_parse_order_date(text, expected):
    assert parse_order_date(text) == expected


@pytest.mark.parametrize(
    ("text", "expected"),
    [("12.50", 12.5), (" 1,299.00 ", 1299.0), ("7", 7.0), ("", None), ("n/a", None)],
)
def test_parse_amount(text, expected):
    assert parse_amount(text) == expected


@pytest.mark.parametrize(
    ("text", "expected"),
    [("3", 3), (" 4 ", 4), ("-2", -2), ("", None), ("two", None), ("2.5", None)],
)
def test_parse_quantity(text, expected):
    assert parse_quantity(text) == expected


def raw_row(**overrides):
    row = {
        "order_id": "ORD-1",
        "order_date": "2026-01-10",
        "customer_id": " c001",
        "sku": " sku-101 ",
        "qty": "2",
        "unit_price": "1,000.00",
        "status": " Delivered ",
    }
    return {**row, **overrides}


def test_clean_row_normalises_values():
    clean, reason = clean_row(raw_row())
    assert reason is None
    assert clean == {
        "order_id": "ORD-1",
        "order_date": date(2026, 1, 10),
        "customer_id": "C001",
        "sku": "SKU-101",
        "qty": 2,
        "unit_price": 1000.0,
        "status": "delivered",
    }


@pytest.mark.parametrize(
    ("overrides", "reason"),
    [
        ({"order_date": "bad"}, "invalid order_date"),
        ({"qty": "0"}, "invalid qty"),
        ({"qty": "x"}, "invalid qty"),
        ({"unit_price": "-1"}, "invalid unit_price"),
        ({"customer_id": "  "}, "missing customer_id"),
        ({"status": "lost"}, "invalid status"),
    ],
)
def test_clean_row_rejects(overrides, reason):
    assert clean_row(raw_row(**overrides)) == (None, reason)


def test_clean_orders_dedupes_rejects_and_logs(caplog):
    raw = pd.DataFrame(
        [raw_row(), raw_row(), raw_row(order_id="ORD-2", qty="-1")]
    )  # row 0 and 1 are exact duplicates
    with caplog.at_level(logging.WARNING):
        clean, rejected = clean_orders(raw)
    assert len(clean) == 1
    assert clean.loc[0, "qty"] == 2
    assert pd.api.types.is_datetime64_any_dtype(clean["order_date"])
    assert list(rejected["order_id"]) == ["ORD-2"]
    assert list(rejected["reason"]) == ["invalid qty"]
    assert "ORD-2" in caplog.text
