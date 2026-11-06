"""P01 - Convert the Temperature  [Easy]  - SOLUTION

Based on LeetCode 2469: https://leetcode.com/problems/convert-the-temperature/

Given a temperature in Celsius, return [kelvin, fahrenheit] where
    kelvin     = celsius + 273.15
    fahrenheit = celsius * 1.80 + 32.00

Example:
    convert_temperature(36.50) -> [309.65, 97.70]

Concepts: arithmetic operators, returning a list, type hints.

Run the tests:
    uv run pytest day1_python_core/solutions/p01_convert_temperature.py
"""

import pytest


def convert_temperature(celsius: float) -> list[float]:
    # Straight arithmetic. Floats aren't exact, so the tests compare with
    # pytest.approx instead of ==.
    kelvin = celsius + 273.15
    fahrenheit = celsius * 1.80 + 32.00
    return [kelvin, fahrenheit]


# --- Tests: don't edit below this line ---------------------------------------


def test_example():
    assert convert_temperature(36.50) == pytest.approx([309.65, 97.70])


def test_freezing_and_boiling():
    assert convert_temperature(0) == pytest.approx([273.15, 32.0])
    assert convert_temperature(100) == pytest.approx([373.15, 212.0])


def test_minus_forty_is_the_same_in_both_scales():
    assert convert_temperature(-40)[1] == pytest.approx(-40.0)
