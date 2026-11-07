"""Validating and normalising raw order rows."""

import logging
from datetime import date, datetime

import pandas as pd

logger = logging.getLogger(__name__)

VALID_STATUSES = {"delivered", "shipped", "cancelled", "returned"}
DATE_FORMATS = ("%Y-%m-%d", "%d/%m/%Y", "%Y-%m-%dT%H:%M:%S")


def parse_order_date(value: str) -> date | None:
    """Parse '2026-03-05', '05/03/2026' or '2026-03-05T10:15:00'. Else None."""
    raise NotImplementedError


def parse_amount(value: str) -> float | None:
    """Parse ' 1,299.00 ' -> 1299.0. Returns None for blanks and junk."""
    raise NotImplementedError


def parse_quantity(value: str) -> int | None:
    """Parse ' 4 ' -> 4. Returns None for blanks, junk and non-integers."""
    raise NotImplementedError


def clean_row(row: dict) -> tuple[dict | None, str | None]:
    """Validate one raw row (all values are strings).

    Returns (clean_row, None) if valid, otherwise (None, reason).
    Checks in this order, returning the FIRST failing reason:
      order_date must parse              -> "invalid order_date"
      qty must be an integer > 0         -> "invalid qty"
      unit_price must be a number > 0    -> "invalid unit_price"
      customer_id must not be blank      -> "missing customer_id"
      status must be in VALID_STATUSES   -> "invalid status"
    The clean row has: order_id (stripped), order_date (a date),
    customer_id and sku (stripped, upper-case), qty (int), unit_price (float),
    status (stripped, lower-case).
    """
    raise NotImplementedError


def clean_orders(raw: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Return (clean_orders, rejected_rows).

    - exact duplicate rows are dropped first (keeping the first copy)
    - every remaining row goes through clean_row()
    - rejected rows keep their raw values plus a 'reason' column
    - each rejection is logged at WARNING level
    """
    raise NotImplementedError
