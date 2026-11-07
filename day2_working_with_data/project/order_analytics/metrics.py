"""Joining reference data and computing business metrics."""

import pandas as pd

COMPLETED = ("delivered", "shipped")  # statuses that count as revenue


def enrich(
    orders: pd.DataFrame, products: pd.DataFrame, customers: pd.DataFrame
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Join product and customer details onto orders.

    Returns (enriched, unmatched). Orders whose sku or customer_id is not in the
    reference data go to `unmatched` with a 'reason' column.
    Adds: name, category, unit_cost (float), city, region,
    revenue = qty * unit_price, cost = qty * unit_cost, profit = revenue - cost.
    """
    raise NotImplementedError


def summarise(enriched: pd.DataFrame, top_n: int = 5) -> dict:
    """Headline numbers for completed (delivered + shipped) orders.

    Returns a JSON-friendly dict:
      orders, revenue, profit, margin_pct, avg_order_value,
      status_counts      {status: count}  (all statuses, not just completed)
      revenue_by_region  {region: revenue} sorted high to low
      revenue_by_category {category: revenue} sorted high to low
      top_products       [{sku, name, revenue, units}] top_n by revenue
      monthly_revenue    {"YYYY-MM": revenue} in month order
    Money values are rounded to 2 decimals.
    """
    raise NotImplementedError
