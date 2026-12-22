"""P07 - Cost and Latency Report  [Easy]  - SOLUTION

Original problem (not from LeetCode).

Turn a day of LLM call records into the numbers an on-call engineer
watches: cost, latency percentiles and error rate per model.

CallRecord(model, input_tokens, output_tokens, latency_ms, ok)
prices: {model: (usd_per_million_input, usd_per_million_output)}

percentile(values, p) -> float
  Nearest-rank method: sort the values, take the one at position
  ceil(p / 100 * n) (1-based). ValueError for no values or p not in (0, 100].
      percentile([10, 20, 30, 40], 50) == 20;  percentile([...], 95) == 40

report(records, prices) -> dict[str, ModelStats]
  One entry per model, keys sorted alphabetically. ModelStats fields:
    calls, errors (records with ok False), error_rate (errors / calls,
    rounded to 4), input_tokens, output_tokens (sums, failed calls included:
    they may still be billed), cost_usd (from the price table, rounded to 6),
    p50_ms, p95_ms (percentile of latency_ms over all calls).
  A model with no price raises ValueError(f"no price for model {model}").

alerts(stats, daily_budget_usd, max_error_rate=0.05) -> list[str]
  - first, if the total cost of all models is above the budget:
      f"total cost {total:.2f} exceeds budget {daily_budget_usd:.2f}"
  - then, for each model (alphabetical) with error_rate > max_error_rate:
      f"{model}: error rate {error_rate:.1%}"

Concepts: grouping, percentiles, dataclasses, money maths.

Run the tests:
    uv run pytest day7_production_and_cloud/solutions/p07_cost_latency_report.py
"""

import math
from collections import defaultdict
from dataclasses import dataclass

import pytest


@dataclass(frozen=True)
class CallRecord:
    model: str
    input_tokens: int
    output_tokens: int
    latency_ms: float
    ok: bool = True


@dataclass
class ModelStats:
    calls: int
    errors: int
    error_rate: float
    input_tokens: int
    output_tokens: int
    cost_usd: float
    p50_ms: float
    p95_ms: float


def percentile(values: list[float], p: float) -> float:
    if not values or not 0 < p <= 100:
        raise ValueError("need values and 0 < p <= 100")
    ordered = sorted(values)
    return ordered[math.ceil(p / 100 * len(ordered)) - 1]


def report(
    records: list[CallRecord], prices: dict[str, tuple[float, float]]
) -> dict[str, ModelStats]:
    by_model: dict[str, list[CallRecord]] = defaultdict(list)
    for record in records:
        by_model[record.model].append(record)
    stats = {}
    for model in sorted(by_model):
        if model not in prices:
            raise ValueError(f"no price for model {model}")
        calls = by_model[model]
        price_in, price_out = prices[model]
        tokens_in = sum(c.input_tokens for c in calls)
        tokens_out = sum(c.output_tokens for c in calls)
        errors = sum(not c.ok for c in calls)
        latencies = [c.latency_ms for c in calls]
        stats[model] = ModelStats(
            calls=len(calls),
            errors=errors,
            error_rate=round(errors / len(calls), 4),
            input_tokens=tokens_in,
            output_tokens=tokens_out,
            cost_usd=round(
                (tokens_in * price_in + tokens_out * price_out) / 1_000_000, 6
            ),
            p50_ms=percentile(latencies, 50),
            p95_ms=percentile(latencies, 95),
        )
    return stats


def alerts(
    stats: dict[str, ModelStats], daily_budget_usd: float, max_error_rate: float = 0.05
) -> list[str]:
    messages = []
    total = sum(s.cost_usd for s in stats.values())
    if total > daily_budget_usd:
        messages.append(f"total cost {total:.2f} exceeds budget {daily_budget_usd:.2f}")
    for model in sorted(stats):
        if stats[model].error_rate > max_error_rate:
            messages.append(f"{model}: error rate {stats[model].error_rate:.1%}")
    return messages


# --- Tests: don't edit below this line ---------------------------------------

PRICES = {"small": (0.10, 0.40), "large": (3.00, 15.00)}


def test_percentile():
    assert percentile([10, 20, 30, 40], 50) == 20
    assert percentile([40, 10, 30, 20], 95) == 40
    assert percentile(list(range(1, 101)), 95) == 95
    assert percentile([7], 50) == 7
    with pytest.raises(ValueError):
        percentile([], 50)
    with pytest.raises(ValueError):
        percentile([1], 0)


def test_report():
    records = [
        CallRecord("small", 1000, 200, 300),
        CallRecord("large", 2000, 500, 2500),
        CallRecord("small", 3000, 100, 500, ok=False),
        CallRecord("small", 1000, 100, 400),
        CallRecord("large", 1000, 1000, 1500),
    ]
    stats = report(records, PRICES)
    assert list(stats) == ["large", "small"]
    assert stats["small"] == ModelStats(
        calls=3,
        errors=1,
        error_rate=0.3333,
        input_tokens=5000,
        output_tokens=400,
        cost_usd=round((5000 * 0.10 + 400 * 0.40) / 1e6, 6),
        p50_ms=400,
        p95_ms=500,
    )
    assert stats["large"].cost_usd == round((3000 * 3.0 + 1500 * 15.0) / 1e6, 6)
    assert (stats["large"].p50_ms, stats["large"].p95_ms) == (1500, 2500)


def test_unknown_model():
    with pytest.raises(ValueError, match="mystery"):
        report([CallRecord("mystery", 1, 1, 1)], PRICES)


def test_alerts():
    stats = {
        "small": ModelStats(100, 10, 0.1, 0, 0, 0.75, 1, 1),
        "large": ModelStats(100, 1, 0.01, 0, 0, 4.5, 1, 1),
    }
    assert alerts(stats, daily_budget_usd=5.0) == [
        "total cost 5.25 exceeds budget 5.00",
        "small: error rate 10.0%",
    ]
    assert alerts(stats, daily_budget_usd=10.0, max_error_rate=0.2) == []
