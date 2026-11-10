"""P09 - A Prompt Evaluation Harness  [Easy]  - SOLUTION

Original problem (not from LeetCode).

Before changing a prompt, measure it. Write a tiny eval harness.

evaluate(classify, golden) -> EvalReport
    classify: a function text -> label (in real life it calls the LLM with
              one prompt version; in the tests it's a plain function)
    golden:   a list of (text, expected_label)
    EvalReport fields:
      total     number of cases
      correct   number where classify(text) == expected
      accuracy  correct / total rounded to 3 decimals (0.0 when total == 0)
      misses    list of (text, expected, got) for every wrong case, in order
      per_label {expected_label: (correct, total)} for each expected label
    If classify raises an exception for a case, that case is a miss with
    got="ERROR" (one broken case must not stop the evaluation).

compare(versions, golden) -> list of (name, accuracy)
    versions: dict name -> classify function
    sorted by accuracy, highest first; ties broken by name A-Z

Concepts: golden datasets, accuracy, per-class breakdowns, robust loops,
sorting with tuple keys. You'll reuse this for real prompts.

Run the tests:
    uv run pytest day4_llms_and_prompting/solutions/p09_eval_harness.py
"""

from collections.abc import Callable
from dataclasses import dataclass, field


@dataclass
class EvalReport:
    total: int
    correct: int
    accuracy: float
    misses: list[tuple[str, str, str]] = field(default_factory=list)
    per_label: dict[str, tuple[int, int]] = field(default_factory=dict)


def evaluate(
    classify: Callable[[str], str], golden: list[tuple[str, str]]
) -> EvalReport:
    correct = 0
    misses: list[tuple[str, str, str]] = []
    counts: dict[str, list[int]] = {}  # label -> [correct, total]
    for text, expected in golden:
        try:
            got = classify(text)
        except Exception:  # one broken case must not stop the run
            got = "ERROR"
        stats = counts.setdefault(expected, [0, 0])
        stats[1] += 1
        if got == expected:
            correct += 1
            stats[0] += 1
        else:
            misses.append((text, expected, got))
    total = len(golden)
    return EvalReport(
        total=total,
        correct=correct,
        accuracy=round(correct / total, 3) if total else 0.0,
        misses=misses,
        per_label={label: (c, t) for label, (c, t) in counts.items()},
    )


def compare(
    versions: dict[str, Callable[[str], str]], golden: list[tuple[str, str]]
) -> list[tuple[str, float]]:
    scores = [(name, evaluate(fn, golden).accuracy) for name, fn in versions.items()]
    return sorted(scores, key=lambda item: (-item[1], item[0]))


# --- Tests: don't edit below this line ---------------------------------------

GOLDEN = [
    ("I was charged twice", "billing"),
    ("App crashes on login", "bug"),
    ("How do I delete my account?", "account"),
    ("Refund still not received", "billing"),
    ("Love the product!", "other"),
]


def keyword_v1(text: str) -> str:
    return "billing" if "charged" in text else "bug" if "crash" in text else "other"


def keyword_v2(text: str) -> str:
    t = text.lower()
    if "charged" in t or "refund" in t:
        return "billing"
    if "crash" in t:
        return "bug"
    return "account" if "account" in t else "other"


def test_evaluate_v1():
    report = evaluate(keyword_v1, GOLDEN)
    assert (report.total, report.correct, report.accuracy) == (5, 3, 0.6)
    assert report.misses == [
        ("How do I delete my account?", "account", "other"),
        ("Refund still not received", "billing", "other"),
    ]
    assert report.per_label == {
        "billing": (1, 2),
        "bug": (1, 1),
        "account": (0, 1),
        "other": (1, 1),
    }


def test_errors_count_as_misses():
    def flaky(text: str) -> str:
        if "Refund" in text:
            raise TimeoutError("model timed out")
        return keyword_v2(text)

    report = evaluate(flaky, GOLDEN)
    assert report.correct == 4
    assert report.misses == [("Refund still not received", "billing", "ERROR")]


def test_empty_golden():
    assert evaluate(keyword_v1, []).accuracy == 0.0


def test_compare_sorts_and_breaks_ties():
    def always_other(text: str) -> str:
        return "other"

    result = compare(
        {
            "v1": keyword_v1,
            "v2": keyword_v2,
            "a_v1_copy": keyword_v1,
            "base": always_other,
        },
        GOLDEN,
    )
    assert result == [("v2", 1.0), ("a_v1_copy", 0.6), ("v1", 0.6), ("base", 0.2)]
