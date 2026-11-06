"""P18 - Order Total  [Easy]  - SOLUTION

Original problem (not from LeetCode).

An online shop needs one flexible function for order totals:

    order_total(*prices, discount_pct=0, tax_pct=0, **fees)

- `prices`: any number of item prices (positional)
- `discount_pct`: percentage off the items' subtotal (keyword-only)
- `fees`: named extra charges, e.g. shipping=5, gift_wrap=2.5 (not discounted)
- `tax_pct`: applied last, to (discounted subtotal + fees) (keyword-only)
- round the result to 2 decimals

    total = (sum(prices) * (1 - discount_pct/100) + all fees) * (1 + tax_pct/100)

Examples:
    order_total(10, 20)                       -> 30.0
    order_total(100, discount_pct=10)         -> 90.0
    order_total(50, 50, discount_pct=20, shipping=5, gift_wrap=2.5, tax_pct=10)
                                              -> 96.25

Concepts: *args (a tuple), **kwargs (a dict: use .values()), keyword-only
parameters, unpacking a list into a call with *.

Run the tests:
    uv run pytest day1_python_core/solutions/p18_order_total.py
"""


def order_total(
    *prices: float, discount_pct: float = 0, tax_pct: float = 0, **fees: float
) -> float:
    subtotal = sum(prices) * (1 - discount_pct / 100)
    with_fees = subtotal + sum(fees.values())
    return round(with_fees * (1 + tax_pct / 100), 2)


# --- Tests: don't edit below this line ---------------------------------------


def test_basic():
    assert order_total() == 0.0
    assert order_total(10, 20) == 30.0
    assert order_total(1.1, 2.2) == 3.3


def test_discount_and_tax():
    assert order_total(100, discount_pct=10) == 90.0
    assert order_total(100, tax_pct=18) == 118.0


def test_fees_are_not_discounted():
    result = order_total(50, 50, discount_pct=20, shipping=5, gift_wrap=2.5, tax_pct=10)
    assert result == 96.25


def test_unpacking_a_cart():
    cart = [19.99, 5.01]
    extras = {"shipping": 4.0}
    assert order_total(*cart, **extras) == 29.0
