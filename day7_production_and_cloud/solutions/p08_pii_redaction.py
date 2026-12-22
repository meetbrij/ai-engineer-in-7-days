r"""P08 - Reversible PII Redaction  [Medium]  - SOLUTION

Original problem (not from LeetCode).

Replace personal data with placeholders before text goes to a third-party
model or into logs, and put it back in the model's answer afterwards.

luhn_valid(digits) -> bool
  The Luhn checksum used by card numbers. Ignore spaces and dashes; False
  for anything that isn't 13 to 19 digits.

Redactor().redact(text) -> Redacted(text, mapping)
  Find, in this order (each step sees the previous step's placeholders):
    EMAIL  r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"
    CARD   r"\b\d(?:[ -]?\d){12,18}\b" AND luhn_valid
    PHONE  r"\+?\(?\d[\d ()-]{7,}\d" with 10 to 15 digits in it
  Replace each with "[LABEL_n]", n counting from 1 per label in order of
  first appearance. The same value always gets the same placeholder.
  mapping is {placeholder: original value}.
  Card checking comes before phones, so a 16-digit number that fails Luhn
  (an order or account number) is left alone instead of being called a
  phone number.

Redactor().restore(text, mapping) -> str
  Put the original values back for every placeholder in the mapping.
  Placeholders the model invented (not in the mapping) stay as they are.

Concepts: regular expressions, checksums, reversible transforms.

Run the tests:
    uv run pytest day7_production_and_cloud/solutions/p08_pii_redaction.py
"""

import re
from dataclasses import dataclass

import pytest

EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
CARD = re.compile(r"\b\d(?:[ -]?\d){12,18}\b")
PHONE = re.compile(r"\+?\(?\d[\d ()-]{7,}\d")


@dataclass
class Redacted:
    text: str
    mapping: dict[str, str]


def luhn_valid(digits: str) -> bool:
    digits = digits.replace(" ", "").replace("-", "")
    if not digits.isdigit() or not 13 <= len(digits) <= 19:
        return False
    total = 0
    for i, ch in enumerate(reversed(digits)):
        n = int(ch)
        if i % 2 == 1:  # double every second digit from the right
            n *= 2
            if n > 9:
                n -= 9
        total += n
    return total % 10 == 0


def _digit_count(value: str) -> int:
    return sum(ch.isdigit() for ch in value)


class Redactor:
    rules = [
        ("EMAIL", EMAIL, lambda v: True),
        ("CARD", CARD, luhn_valid),
        ("PHONE", PHONE, lambda v: 10 <= _digit_count(v) <= 15),
    ]

    def redact(self, text: str) -> Redacted:
        mapping: dict[str, str] = {}
        for label, pattern, accept in self.rules:
            seen: dict[str, str] = {}

            def replace(match: re.Match, label=label, accept=accept, seen=seen) -> str:
                value = match.group(0)
                if not accept(value):
                    return value
                if value not in seen:
                    seen[value] = f"[{label}_{len(seen) + 1}]"
                    mapping[seen[value]] = value
                return seen[value]

            text = pattern.sub(replace, text)
        return Redacted(text, mapping)

    def restore(self, text: str, mapping: dict[str, str]) -> str:
        for placeholder, value in mapping.items():
            text = text.replace(placeholder, value)
        return text


# --- Tests: don't edit below this line ---------------------------------------


@pytest.mark.parametrize(
    ("number", "valid"),
    [
        ("4111 1111 1111 1111", True),
        ("4111-1111-1111-1111", True),
        ("5500005555555559", True),
        ("4111 1111 1111 1112", False),
        ("1234", False),
        ("abcd efgh ijkl mnop", False),
    ],
)
def test_luhn(number, valid):
    assert luhn_valid(number) is valid


def test_redact_all_kinds():
    text = (
        "I'm asha.k@example.com (or ASHA@work.co.in). Card 4111 1111 1111 1111, "
        "phone +91 98765 43210."
    )
    result = Redactor().redact(text)
    assert (
        result.text == "I'm [EMAIL_1] (or [EMAIL_2]). Card [CARD_1], phone [PHONE_1]."
    )
    assert result.mapping == {
        "[EMAIL_1]": "asha.k@example.com",
        "[EMAIL_2]": "ASHA@work.co.in",
        "[CARD_1]": "4111 1111 1111 1111",
        "[PHONE_1]": "+91 98765 43210",
    }


def test_same_value_same_placeholder():
    result = Redactor().redact("a@b.com wrote to c@d.org, then a@b.com again")
    assert result.text == "[EMAIL_1] wrote to [EMAIL_2], then [EMAIL_1] again"


def test_numbers_that_are_not_pii_are_kept():
    text = "Account 1234 5678 9012 3456, order ORD-48213, 30 days, version 2.4.0"
    assert Redactor().redact(text).text == text


def test_phone_formats():
    result = Redactor().redact("Call (020) 7946-0958 or 555-0100.")
    assert result.text == "Call [PHONE_1] or 555-0100."


def test_restore():
    redactor = Redactor()
    result = redactor.redact("Email asha.k@example.com about card 4111111111111111.")
    reply = "We emailed [EMAIL_1]; card [CARD_1] was refunded. See [EMAIL_9]."
    assert redactor.restore(reply, result.mapping) == (
        "We emailed asha.k@example.com; card 4111111111111111 was refunded. "
        "See [EMAIL_9]."
    )


def test_nothing_to_redact():
    assert Redactor().redact("Where is my parcel?") == Redacted(
        "Where is my parcel?", {}
    )
