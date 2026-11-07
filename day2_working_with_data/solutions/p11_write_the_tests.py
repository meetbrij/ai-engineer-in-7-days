"""P11 - Write the Tests  [Medium]  - SOLUTION

Original problem (not from LeetCode).

This time the function is written for you. YOUR job is the tests.

shipping_cost(weight_kg, zone, express=False) rules:
  - zone base fee:   local 5.00, national 8.00, international 20.00
  - per-kg rate:     local/national 1.50, international 4.00
  - weight is rounded UP to the next whole kg (2.1 kg -> 3 kg), minimum 1 kg
  - express multiplies the total by 1.5, but is NOT available for
    international (raise ValueError)
  - weight <= 0 or an unknown zone raises ValueError
  - the result is rounded to 2 decimals

    shipping_cost(2.1, "local")          -> 9.5    (5 + 3 * 1.5)
    shipping_cost(1, "national", True)   -> 14.25  ((8 + 1.5) * 1.5)

1. Replace every pytest.fail(...) below with a real test. Use parametrize
   at least once and pytest.raises at least once. All tests should pass.
2. Now prove your tests are good: set USE_BUGGY = True at the top and re-run.
   The buggy version has THREE different bugs. Good tests catch all three:
   at least three of your tests should now FAIL. If not, add tests until they do.
3. Set USE_BUGGY back to False.

Concepts: writing tests, parametrize, pytest.raises, pytest.approx,
          testing edge cases and boundaries, "testing your tests".

Run the tests:
    uv run pytest day2_working_with_data/solutions/p11_write_the_tests.py
"""

import math

import pytest

USE_BUGGY = False  # step 2: flip to True


def _shipping_cost(weight_kg: float, zone: str, express: bool = False) -> float:
    base = {"local": 5.0, "national": 8.0, "international": 20.0}
    per_kg = {"local": 1.5, "national": 1.5, "international": 4.0}
    if zone not in base:
        raise ValueError(f"unknown zone: {zone}")
    if weight_kg <= 0:
        raise ValueError("weight must be positive")
    if express and zone == "international":
        raise ValueError("express is not available for international")
    kg = max(1, math.ceil(weight_kg))
    total = base[zone] + kg * per_kg[zone]
    if express:
        total *= 1.5
    return round(total, 2)


def _shipping_cost_buggy(weight_kg: float, zone: str, express: bool = False) -> float:
    base = {"local": 5.0, "national": 8.0, "international": 20.0}
    per_kg = {"local": 1.5, "national": 1.5, "international": 4.0}
    if zone not in base:
        raise ValueError(f"unknown zone: {zone}")
    if weight_kg < 0:
        raise ValueError("weight must be positive")
    kg = max(1, round(weight_kg))
    total = base[zone] + kg * per_kg[zone]
    if express:
        total *= 1.5
    return round(total, 2)


shipping_cost = _shipping_cost_buggy if USE_BUGGY else _shipping_cost

# --- Tests: don't edit below this line ---------------------------------------


def test_local_example():
    assert shipping_cost(2.1, "local") == 9.5


@pytest.mark.parametrize(
    ("zone", "expected"),
    [("local", 6.5), ("national", 9.5), ("international", 24.0)],
)
def test_each_zone(zone, expected):
    assert shipping_cost(1, zone) == expected


@pytest.mark.parametrize(
    ("weight", "charged_kg"),
    [(0.2, 1), (1.0, 1), (1.01, 2), (2.1, 3), (2.5, 3), (2.9, 3)],
)
def test_weight_rounds_up_and_has_a_minimum(weight, charged_kg):
    assert shipping_cost(weight, "local") == pytest.approx(5.0 + 1.5 * charged_kg)


def test_express_surcharge():
    assert shipping_cost(1, "national", express=True) == 14.25
    assert shipping_cost(3, "local", express=True) == pytest.approx(14.25)


def test_international_express_is_rejected():
    with pytest.raises(ValueError, match="express"):
        shipping_cost(1, "international", express=True)


@pytest.mark.parametrize(
    ("weight", "zone"),
    [(0, "local"), (-1, "local"), (1, "mars"), (1, "LOCAL")],
)
def test_invalid_inputs(weight, zone):
    with pytest.raises(ValueError):
        shipping_cost(weight, zone)
