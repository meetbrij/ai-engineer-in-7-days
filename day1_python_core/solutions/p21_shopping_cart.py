"""P21 - Shopping Cart  [Easy]  - SOLUTION

Original problem (not from LeetCode).

Complete the ShoppingCart dataclass. CartItem is already written for you.

    cart = ShoppingCart()
    cart.add("MUG", 8.5, qty=2)
    cart.add("PEN", 1.25)
    cart.add("MUG", 8.5)        # existing SKU: increase qty to 3
    cart.total   -> 26.75       # a @property, rounded to 2 decimals
    len(cart)    -> 4           # total number of units, via __len__
    "PEN" in cart -> True       # via __contains__
    cart.remove("MUG", qty=3)   # qty hits 0, so the SKU disappears
    "MUG" in cart -> False

remove() on a SKU that isn't in the cart raises KeyError (a plain
`del self.items[sku]` or `self.items[sku]` on a missing key does that for you).

Concepts: @dataclass, field(default_factory=dict), @property, dunder methods.

Run the tests:
    uv run pytest day1_python_core/solutions/p21_shopping_cart.py
"""

from dataclasses import dataclass, field

import pytest


@dataclass
class CartItem:
    sku: str
    price: float
    qty: int = 1


@dataclass
class ShoppingCart:
    items: dict[str, CartItem] = field(default_factory=dict)

    def add(self, sku: str, price: float, qty: int = 1) -> None:
        if sku in self.items:
            self.items[sku].qty += qty
        else:
            self.items[sku] = CartItem(sku, price, qty)

    def remove(self, sku: str, qty: int = 1) -> None:
        item = self.items[sku]  # KeyError if missing, as required
        item.qty -= qty
        if item.qty <= 0:
            del self.items[sku]

    @property
    def total(self) -> float:
        return round(sum(i.price * i.qty for i in self.items.values()), 2)

    def __len__(self) -> int:
        return sum(i.qty for i in self.items.values())

    def __contains__(self, sku: str) -> bool:
        return sku in self.items


# --- Tests: don't edit below this line ---------------------------------------


def test_add_and_total():
    cart = ShoppingCart()
    cart.add("MUG", 8.5, qty=2)
    cart.add("PEN", 1.25)
    cart.add("MUG", 8.5)
    assert cart.items["MUG"].qty == 3
    assert cart.total == 26.75
    assert len(cart) == 4
    assert "PEN" in cart


def test_remove():
    cart = ShoppingCart()
    cart.add("MUG", 8.5, qty=3)
    cart.remove("MUG")
    assert cart.items["MUG"].qty == 2
    cart.remove("MUG", qty=2)
    assert "MUG" not in cart
    assert len(cart) == 0
    assert cart.total == 0


def test_remove_missing_raises_key_error():
    with pytest.raises(KeyError):
        ShoppingCart().remove("NOPE")


def test_carts_dont_share_items():
    a, b = ShoppingCart(), ShoppingCart()
    a.add("X", 1.0)
    assert "X" not in b
