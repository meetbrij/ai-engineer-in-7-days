"""P01 - Parse Money  [Easy]

Original problem (not from LeetCode).

Payment exports from different systems format amounts differently. Write
parse_money(text) that returns a Decimal rounded to 2 places:

    "1,299.50"     -> Decimal("1299.50")
    "  $ 42 "      -> Decimal("42.00")     currency symbol $ € £ ₹ allowed in front
    "INR 1,00,000" -> Decimal("100000.00") or a 3-letter currency code + space
    "-15.5"        -> Decimal("-15.50")
    "(250.00)"     -> Decimal("-250.00")   accounting style: brackets = negative

Errors: raise InvalidAmountError (already defined below, a ValueError subclass)
    - for blank input: message "empty amount"
    - for anything that isn't a number: message mentioning the original text,
      raised `from` the original exception, so exc.__cause__ is set

Hints: Decimal("abc") raises decimal.InvalidOperation.
       value.quantize(Decimal("0.01")) rounds to 2 places.

Concepts: custom exceptions, raise ... from ..., str methods, Decimal.

Run the tests:
    uv run pytest day2_working_with_data/practice/p01_parse_money.py
"""

from decimal import Decimal, InvalidOperation

import pytest

SYMBOLS = "$€£₹"


class InvalidAmountError(ValueError):
    """Raised when text can't be parsed as a money amount."""


def parse_money(text: str) -> Decimal:
    print("text: ", text)
    cleaned = text.strip()
    if not cleaned:
        raise InvalidAmountError("empty amount")

    negative = cleaned.startswith("(") and cleaned.endswith(")")
    if negative:
        print("encountered negative")
        cleaned = cleaned[1:-1].strip()

    if cleaned[:1] in SYMBOLS:
        print("encountered symbols like € £ ₹")
        cleaned = cleaned[1:].strip()
    elif len(cleaned) > 4 and cleaned[:3].isalpha() and cleaned[3] == " ":
        print("encountered INR, EUR, USD kinda value")
        cleaned = cleaned[4:].strip()

    cleaned = cleaned.replace(",", "")
    print("cleaned: ", cleaned)
    try:
        value = Decimal(cleaned)
    except InvalidOperation as exc:
        raise InvalidAmountError(f"not a valid amount: {text!r}") from exc
    if negative:
        value = -value
    print("value: ", value.quantize(Decimal("0.01")))
    return value.quantize(Decimal("0.01"))
    # raise NotImplementedError


parse_money("1,299.50")
parse_money("  $ 42 ")
parse_money("€7.5")
parse_money("INR 1,00,000")
parse_money("-15.5")
parse_money("(250.00)")
parse_money("($ 1,000)")
(parse_money("0.005"),)  # Decimal rounds half to even by default

# --- Tests: don't edit below this line ---------------------------------------


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("1,299.50", "1299.50"),
        ("  $ 42 ", "42.00"),
        ("€7.5", "7.50"),
        ("INR 1,00,000", "100000.00"),
        ("-15.5", "-15.50"),
        ("(250.00)", "-250.00"),
        ("($ 1,000)", "-1000.00"),
        ("0.005", "0.00"),  # Decimal rounds half to even by default
    ],
)
def test_valid_amounts(text, expected):
    result = parse_money(text)
    assert isinstance(result, Decimal)
    assert result == Decimal(expected)


@pytest.mark.parametrize("text", ["", "   "])
def test_empty(text):
    with pytest.raises(InvalidAmountError, match="empty amount"):
        parse_money(text)


@pytest.mark.parametrize("text", ["abc", "12..5", "$", "1 2"])
def test_invalid_is_chained(text):
    with pytest.raises(InvalidAmountError) as info:
        parse_money(text)
    assert repr(text) in str(info.value) or text.strip() in str(info.value)
    assert isinstance(info.value.__cause__, InvalidOperation)


def test_is_a_value_error():
    assert issubclass(InvalidAmountError, ValueError)
