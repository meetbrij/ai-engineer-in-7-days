import pandas as pd
import pytest

from order_analytics.metrics import enrich, summarise


@pytest.fixture
def products():
    return pd.DataFrame(
        {
            "sku": ["A", "B"],
            "name": ["Apple", "Banana"],
            "category": ["Fruit", "Fruit"],
            "unit_cost": ["1.00", "0.50"],  # text, as read from CSV
            "list_price": ["2.00", "1.00"],
        }
    )


@pytest.fixture
def customers():
    return pd.DataFrame(
        {
            "customer_id": ["C1", "C2"],
            "name": ["Asha", "Ravi"],
            "city": ["Pune", "Delhi"],
            "region": ["West", "North"],
            "signup_date": ["2025-01-01", "2025-01-01"],
        }
    )


@pytest.fixture
def orders():
    return pd.DataFrame(
        {
            "order_id": ["O1", "O2", "O3", "O4", "O5"],
            "order_date": pd.to_datetime(
                ["2026-01-05", "2026-01-20", "2026-02-02", "2026-02-03", "2026-02-04"]
            ),
            "customer_id": ["C1", "C2", "C1", "C9", "C2"],
            "sku": ["A", "B", "A", "A", "Z"],
            "qty": [3, 4, 1, 1, 1],
            "unit_price": [2.0, 1.0, 2.0, 2.0, 5.0],
            "status": ["delivered", "shipped", "cancelled", "delivered", "delivered"],
        }
    )


def test_enrich_joins_and_computes(orders, products, customers):
    enriched, unmatched = enrich(orders, products, customers)
    assert list(enriched["order_id"]) == ["O1", "O2", "O3"]
    first = enriched.iloc[0]
    assert (first["name"], first["region"]) == ("Apple", "West")
    assert (first["revenue"], first["cost"], first["profit"]) == (6.0, 3.0, 3.0)
    assert dict(zip(unmatched["order_id"], unmatched["reason"], strict=True)) == {
        "O4": "unknown customer",
        "O5": "unknown sku",
    }


def test_summarise(orders, products, customers):
    enriched, _ = enrich(orders, products, customers)
    s = summarise(enriched, top_n=1)
    assert s["orders"] == 2  # cancelled O3 doesn't count
    assert s["revenue"] == 10.0  # 6 + 4
    assert s["profit"] == 5.0  # (6-3) + (4-2)
    assert s["margin_pct"] == 50.0
    assert s["avg_order_value"] == 5.0
    assert s["status_counts"] == {"cancelled": 1, "delivered": 1, "shipped": 1}
    assert s["revenue_by_region"] == {"West": 6.0, "North": 4.0}
    assert s["revenue_by_category"] == {"Fruit": 10.0}
    assert s["top_products"] == [
        {"sku": "A", "name": "Apple", "revenue": 6.0, "units": 3}
    ]
    assert s["monthly_revenue"] == {"2026-01": 10.0}
