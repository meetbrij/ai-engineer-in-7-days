"""P11 - Write the Tests  [Medium]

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
    uv run pytest day2_working_with_data/practice/p11_write_the_tests.py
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
    pytest.fail("TODO: shipping_cost(2.1, 'local') should be 9.5")


def test_each_zone():
    pytest.fail("TODO: use @pytest.mark.parametrize to check all three zones")


def test_weight_rounds_up_and_has_a_minimum():
    pytest.fail("TODO: e.g. 2.1 kg is charged as 3 kg; 0.2 kg as 1 kg")


def test_express_surcharge():
    pytest.fail("TODO: express multiplies the total by 1.5")


def test_international_express_is_rejected():
    pytest.fail("TODO: use pytest.raises(ValueError)")


def test_invalid_inputs():
    pytest.fail("TODO: zero/negative weight and unknown zone raise ValueError")
