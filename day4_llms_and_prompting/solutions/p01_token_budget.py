"""P01 - Token and Cost Budget  [Easy]  - SOLUTION

Original problem (not from LeetCode).

Before calling a model, production code estimates tokens to check limits
and costs. Real tokenisers vary by model, so use the common rule of thumb:
1 token ≈ 4 characters.

estimate_tokens(text)
    ceil(len(text) / 4); 0 for an empty string.

estimate_messages_tokens(messages)
    Each message costs estimate_tokens(content) + 4 (role and formatting
    overhead), plus 3 tokens for the whole request (priming the reply).
    messages is a list of {"role": ..., "content": ...}.

call_cost_usd(input_tokens, output_tokens, price_in_per_m, price_out_per_m)
    Prices are USD per 1,000,000 tokens. Return the cost rounded to 6 decimals.

fits_context(messages, max_output_tokens, context_window)
    True if estimate_messages_tokens(messages) + max_output_tokens
    <= context_window. The answer has to fit too!

Concepts: tokens, context windows, input vs output pricing, math.ceil.

Run the tests:
    uv run pytest day4_llms_and_prompting/solutions/p01_token_budget.py
"""

import math

import pytest


def estimate_tokens(text: str) -> int:
    return math.ceil(len(text) / 4)  # ceil(0 / 4) == 0


def estimate_messages_tokens(messages: list[dict]) -> int:
    per_message = sum(estimate_tokens(m["content"]) + 4 for m in messages)
    return per_message + 3


def call_cost_usd(
    input_tokens: int, output_tokens: int, price_in_per_m: float, price_out_per_m: float
) -> float:
    cost = (input_tokens * price_in_per_m + output_tokens * price_out_per_m) / 1_000_000
    return round(cost, 6)


def fits_context(
    messages: list[dict], max_output_tokens: int, context_window: int
) -> bool:
    return estimate_messages_tokens(messages) + max_output_tokens <= context_window


# --- Tests: don't edit below this line ---------------------------------------


@pytest.mark.parametrize(
    ("text", "expected"),
    [("", 0), ("a", 1), ("abcd", 1), ("abcde", 2), ("x" * 400, 100), ("x" * 401, 101)],
)
def test_estimate_tokens(text, expected):
    assert estimate_tokens(text) == expected


def test_estimate_messages_tokens():
    messages = [
        {"role": "system", "content": "You are helpful."},  # 16 chars -> 4 (+4)
        {"role": "user", "content": "Hi"},  # 2 chars -> 1 (+4)
    ]
    assert estimate_messages_tokens(messages) == 4 + 4 + 1 + 4 + 3
    assert estimate_messages_tokens([]) == 3


def test_call_cost():
    assert call_cost_usd(1_000_000, 0, 0.5, 1.5) == 0.5
    assert call_cost_usd(800, 150, 0.5, 1.5) == 0.000625
    assert call_cost_usd(10, 10, 0, 0) == 0.0


def test_daily_workload_cost():
    per_ticket = call_cost_usd(800, 150, 0.50, 1.50)
    assert round(per_ticket * 10_000, 2) == 6.25


def test_fits_context():
    messages = [{"role": "user", "content": "x" * 400}]  # 100 + 4 + 3 = 107
    assert fits_context(messages, max_output_tokens=93, context_window=200) is True
    assert fits_context(messages, max_output_tokens=94, context_window=200) is False
