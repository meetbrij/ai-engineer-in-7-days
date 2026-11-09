"""P06 - Model a camelCase Order API  [Medium]  - SOLUTION

Original problem (not from LeetCode).

An e-commerce partner API sends orders like this:

    {
      "orderId": "ORD-1042",
      "createdAt": "2026-03-05T10:15:00Z",
      "status": "PAID",
      "customer": {"customerId": "C-7", "email": " Meera@Shop.COM "},
      "lineItems": [
        {"sku": "MUG-01", "unitPrice": 9.5, "quantity": 2},
        {"sku": "LAMP-02", "unitPrice": 34.0, "quantity": 1}
      ],
      "couponCode": null,
      "partnerInternalScore": 0.93
    }

Write three Pydantic models: Customer, LineItem and Order.

  - all models accept camelCase keys (alias_generator=to_camel) AND
    snake_case names (populate_by_name=True); unknown fields are ignored
  - Customer: customer_id (str), email (str): strip + lower-case it, and
              reject it (ValueError "invalid email") if it has no "@"
  - LineItem: sku (str, non-empty), unit_price (float > 0), quantity (int >= 1)
  - Order:    order_id (str), created_at (datetime), customer (Customer),
              status: one of "pending", "paid", "shipped", "cancelled".
                Accept any case from the API ("PAID" -> "paid"): use a
                field_validator with mode="before" to lower-case it before the
                Literal check runs
              line_items (list[LineItem], at least one)
              coupon_code (str | None, default None)
              total: a @computed_field property, sum of unit_price * quantity,
                rounded to 2

Concepts: nested models, aliases, Field constraints, field_validator
(before vs after), Literal, computed_field, model_dump(by_alias=True).

Run the tests:
    uv run pytest day3_apis_and_services/solutions/p06_order_model.py
"""

from datetime import UTC, datetime
from typing import Literal

import pytest
from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    ValidationError,
    computed_field,
    field_validator,
)
from pydantic.alias_generators import to_camel

CAMEL = ConfigDict(alias_generator=to_camel, populate_by_name=True)


class Customer(BaseModel):
    model_config = CAMEL

    customer_id: str
    email: str

    @field_validator("email")
    @classmethod
    def normalise_email(cls, value: str) -> str:
        value = value.strip().lower()
        if "@" not in value:
            raise ValueError("invalid email")
        return value


class LineItem(BaseModel):
    model_config = CAMEL

    sku: str = Field(min_length=1)
    unit_price: float = Field(gt=0)
    quantity: int = Field(ge=1)


class Order(BaseModel):
    model_config = CAMEL

    order_id: str
    created_at: datetime
    status: Literal["pending", "paid", "shipped", "cancelled"]
    customer: Customer
    line_items: list[LineItem] = Field(min_length=1)
    coupon_code: str | None = None

    @field_validator("status", mode="before")  # runs BEFORE the Literal check
    @classmethod
    def lower_case_status(cls, value: object) -> object:
        return value.lower() if isinstance(value, str) else value

    @computed_field
    @property
    def total(self) -> float:
        return round(sum(i.unit_price * i.quantity for i in self.line_items), 2)


# --- Tests: don't edit below this line ---------------------------------------

PAYLOAD = {
    "orderId": "ORD-1042",
    "createdAt": "2026-03-05T10:15:00Z",
    "status": "PAID",
    "customer": {"customerId": "C-7", "email": " Meera@Shop.COM "},
    "lineItems": [
        {"sku": "MUG-01", "unitPrice": 9.5, "quantity": 2},
        {"sku": "LAMP-02", "unitPrice": 34.0, "quantity": 1},
    ],
    "couponCode": None,
    "partnerInternalScore": 0.93,
}


def test_parses_camel_case_payload():
    order = Order.model_validate(PAYLOAD)
    assert order.order_id == "ORD-1042"
    assert order.created_at == datetime(2026, 3, 5, 10, 15, tzinfo=UTC)
    assert order.status == "paid"
    assert order.customer.customer_id == "C-7"
    assert order.customer.email == "meera@shop.com"
    assert [i.sku for i in order.line_items] == ["MUG-01", "LAMP-02"]
    assert order.total == 53.0


def test_snake_case_names_also_work():
    order = Order(
        order_id="O-1",
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
        status="pending",
        customer=Customer(customer_id="C-1", email="a@b.co"),
        line_items=[LineItem(sku="X", unit_price=1.25, quantity=3)],
    )
    assert order.total == 3.75


def test_dump_by_alias_round_trips():
    order = Order.model_validate(PAYLOAD)
    dumped = order.model_dump(mode="json", by_alias=True)
    assert dumped["orderId"] == "ORD-1042"
    assert dumped["lineItems"][0]["unitPrice"] == 9.5
    assert dumped["total"] == 53.0
    assert "partnerInternalScore" not in dumped  # unknown fields are dropped
    assert Order.model_validate(dumped).total == 53.0


@pytest.mark.parametrize(
    ("change", "bad_location"),
    [
        ({"status": "lost"}, ("status",)),
        ({"lineItems": []}, ("lineItems",)),
        (
            {"customer": {"customerId": "C-7", "email": "no-at-sign"}},
            ("customer", "email"),
        ),
        (
            {"lineItems": [{"sku": "A", "unitPrice": 0, "quantity": 1}]},
            ("lineItems", 0, "unitPrice"),
        ),
        (
            {"lineItems": [{"sku": "", "unitPrice": 1, "quantity": 1}]},
            ("lineItems", 0, "sku"),
        ),
        (
            {"lineItems": [{"sku": "A", "unitPrice": 1, "quantity": 0}]},
            ("lineItems", 0, "quantity"),
        ),
    ],
)
def test_validation_errors(change, bad_location):
    with pytest.raises(ValidationError) as info:
        Order.model_validate({**PAYLOAD, **change})
    assert [e["loc"] for e in info.value.errors()] == [bad_location]


def test_invalid_email_message():
    with pytest.raises(ValidationError, match="invalid email"):
        Customer.model_validate({"customerId": "C", "email": "nope"})
