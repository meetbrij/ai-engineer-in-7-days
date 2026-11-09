"""P03 - Receipt Line  [Easy]

Original problem (not from LeetCode).

Build one line of a till receipt, exactly `width` characters long:

    "<item> x<qty>" + dots + "<currency><line total>"

- line total = qty * unit_price, with a thousands separator and 2 decimals
- dots fill the gap so the line is exactly `width` long
- always use at least one dot, even if that makes the line longer than width
- `currency` and `width` must be keyword-only arguments
  (defaults: currency="$", width=32)

Examples:
    receipt_line("Headphones", 3, 1499.5)
        -> "Headphones x3..........$4,498.50"     (32 chars)
    receipt_line("Tea", 2, 15, currency="₹", width=20)
        -> "Tea x2........₹30.00"

Concepts: f-strings with format specs, len(), string repetition ("." * n),
keyword-only arguments (the bare * in the signature).

Run the tests:
    uv run pytest day1_python_core/practice/p03_receipt_line.py
"""

import pytest


def receipt_line(
    item: str, qty: int, unit_price: float, *, currency: str = "$", width: int = 32
) -> str:
    total = qty * unit_price
    item_price = f"{currency}{total:,.2f}"
    quantity = f"x{qty}"
    # print(item_price, quantity)
    dot_len = width - len(item) - len(item_price) - len(quantity) - 1
    dot_len = 1 if dot_len < 1 else dot_len
    print(dot_len)
    print(f"{item} {quantity}{'.' * dot_len}{item_price}")
    return f"{item} {quantity}{'.' * dot_len}{item_price}"


def receipt_line_sample(
    item: str, qty: int, unit_price: float, *, currency: str = "$", width: int = 32
) -> str:
    left = f"{item} x{qty}"
    right = f"{currency}{qty * unit_price:,.2f}"
    dots = max(1, width - len(left) - len(right))  # at least one dot
    return left + "." * dots + right


receipt_line("Headphones", 3, 1499.5)
receipt_line("Very long product name", 1, 5, width=20)


# --- Tests: don't edit below this line ---------------------------------------


def test_default_width():
    line = receipt_line("Headphones", 3, 1499.5)
    assert line == "Headphones x3..........$4,498.50"
    assert len(line) == 32


def test_custom_currency_and_width():
    assert receipt_line("Tea", 2, 15, currency="₹", width=20) == "Tea x2........₹30.00"


def test_too_long_still_has_one_dot():
    assert receipt_line("Very long product name", 1, 5, width=20) == (
        "Very long product name x1.$5.00"
    )


def test_currency_and_width_are_keyword_only():
    with pytest.raises(TypeError):
        receipt_line("Tea", 2, 15, "₹")  # positional currency must fail
