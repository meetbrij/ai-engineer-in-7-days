"""Validating and normalising raw order rows."""

import logging
from datetime import date, datetime

import pandas as pd

logger = logging.getLogger(__name__)

VALID_STATUSES = {"delivered", "shipped", "cancelled", "returned"}
DATE_FORMATS = ("%Y-%m-%d", "%d/%m/%Y", "%Y-%m-%dT%H:%M:%S")


def parse_order_date(value: str) -> date | None:
    """Parse '2026-03-05', '05/03/2026' or '2026-03-05T10:15:00'. Else None."""
    value = value.strip()
    for fmt in DATE_FORMATS:
        try:
            return datetime.strptime(value, fmt).date()
        except ValueError:
            continue
    return None


def parse_amount(value: str) -> float | None:
    """Parse ' 1,299.00 ' -> 1299.0. Returns None for blanks and junk."""
    try:
        return float(value.replace(",", "").strip())
    except ValueError:
        return None


def parse_quantity(value: str) -> int | None:
    """Parse ' 4 ' -> 4. Returns None for blanks, junk and non-integers."""
    try:
        return int(value.strip())
    except ValueError:
        return None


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
    order_date = parse_order_date(row["order_date"])
    qty = parse_quantity(row["qty"])
    unit_price = parse_amount(row["unit_price"])
    customer_id = row["customer_id"].strip().upper()
    sku = row["sku"].strip().upper()
    status = row["status"].strip().lower()

    if order_date is None:
        return None, "invalid order_date"
    if qty is None or qty <= 0:
        return None, "invalid qty"
    if unit_price is None or unit_price <= 0:
        return None, "invalid unit_price"
    if not customer_id:
        return None, "missing customer_id"
    if status not in VALID_STATUSES:
        return None, "invalid status"
    clean = {
        "order_id": row["order_id"].strip(),
        "order_date": order_date,
        "customer_id": customer_id,
        "sku": sku,
        "qty": qty,
        "unit_price": unit_price,
        "status": status,
    }
    return clean, None


def clean_orders(raw: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Return (clean_orders, rejected_rows).

    - exact duplicate rows are dropped first (keeping the first copy)
    - every remaining row goes through clean_row()
    - rejected rows keep their raw values plus a 'reason' column
    - each rejection is logged at WARNING level
    """
    deduped = raw.drop_duplicates()
    dropped = len(raw) - len(deduped)
    if dropped:
        logger.info("Dropped %d duplicate rows", dropped)

    good, bad = [], []
    for row in deduped.to_dict(orient="records"):
        clean, reason = clean_row(row)
        if clean is None:
            logger.warning("Rejected %s: %s", row.get("order_id", "?"), reason)
            bad.append({**row, "reason": reason})
        else:
            good.append(clean)

    clean_df = pd.DataFrame(good, columns=list(good[0]) if good else None)
    if not clean_df.empty:
        clean_df["order_date"] = pd.to_datetime(clean_df["order_date"])
    rejected_df = pd.DataFrame(bad, columns=[*raw.columns, "reason"])
    logger.info("Kept %d rows, rejected %d", len(clean_df), len(rejected_df))
    return clean_df, rejected_df
