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
    products = products.assign(unit_cost=products["unit_cost"].astype(float))
    merged = orders.merge(
        products[["sku", "name", "category", "unit_cost"]],
        on="sku",
        how="left",
        indicator="_product",
    ).merge(
        customers[["customer_id", "city", "region"]],
        on="customer_id",
        how="left",
        indicator="_customer",
    )
    no_product = merged["_product"] == "left_only"
    no_customer = merged["_customer"] == "left_only"
    bad = no_product | no_customer

    unmatched = merged.loc[bad, list(orders.columns)].copy()
    unmatched["reason"] = no_product[bad].map(
        {True: "unknown sku", False: "unknown customer"}
    )
    enriched = merged.loc[~bad].drop(columns=["_product", "_customer"])
    enriched = enriched.assign(
        revenue=(enriched["qty"] * enriched["unit_price"]).round(2),
        cost=(enriched["qty"] * enriched["unit_cost"]).round(2),
    )
    enriched["profit"] = (enriched["revenue"] - enriched["cost"]).round(2)
    return enriched.reset_index(drop=True), unmatched.reset_index(drop=True)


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
    done = enriched[enriched["status"].isin(COMPLETED)]
    revenue = round(float(done["revenue"].sum()), 2)
    profit = round(float(done["profit"].sum()), 2)
    by_region = done.groupby("region")["revenue"].sum().sort_values(ascending=False)
    by_category = done.groupby("category")["revenue"].sum().sort_values(ascending=False)
    top = (
        done.groupby(["sku", "name"], as_index=False)
        .agg(revenue=("revenue", "sum"), units=("qty", "sum"))
        .sort_values(["revenue", "sku"], ascending=[False, True])
        .head(top_n)
    )
    monthly = done.groupby(done["order_date"].dt.strftime("%Y-%m"))["revenue"].sum()
    return {
        "orders": len(done),
        "revenue": revenue,
        "profit": profit,
        "margin_pct": round(100 * profit / revenue, 1) if revenue else 0.0,
        "avg_order_value": round(revenue / len(done), 2) if len(done) else 0.0,
        "status_counts": enriched["status"].value_counts().sort_index().to_dict(),
        "revenue_by_region": {k: round(float(v), 2) for k, v in by_region.items()},
        "revenue_by_category": {k: round(float(v), 2) for k, v in by_category.items()},
        "top_products": [
            {
                "sku": r.sku,
                "name": r.name,
                "revenue": round(float(r.revenue), 2),
                "units": int(r.units),
            }
            for r in top.itertuples()
        ],
        "monthly_revenue": {k: round(float(v), 2) for k, v in monthly.items()},
    }
