"""P07 - Retrieval Metrics on a Golden Set  [Easy]  - SOLUTION

Original problem (not from LeetCode).

Score a retriever on a golden set before an LLM is involved.

Per question (ranked = retrieved ids, best first; relevant = set of
correct ids; only the first k results count):

  hit_at_k(ranked, relevant, k) -> bool
      True if any of the top k is relevant.
  recall_at_k(ranked, relevant, k) -> float
      (relevant ids found in the top k) / len(relevant). Count each relevant
      id once, even if the retriever returned it twice.
  reciprocal_rank(ranked, relevant, k) -> float
      1 / (position of the first relevant id in the top k), positions
      starting at 1; 0.0 if there is none.

  All three raise ValueError if relevant is empty or k < 1.

Over a golden set:

  evaluate(retrieve, golden, k=5) -> RetrievalReport
      retrieve(question) -> list[str]; golden is a list of
      (question, relevant_ids). Call retrieve once per question.
      hit_rate, recall and mrr are the averages over all questions, rounded
      to 4 decimals. misses lists (question, top_k_ids) for every question
      WITHOUT a hit, in golden order. Raise ValueError for an empty golden.

Concepts: sets, generator expressions, averages, dataclasses.

Run the tests:
    uv run pytest day5_rag/solutions/p07_retrieval_metrics.py
"""

from collections.abc import Callable
from dataclasses import dataclass, field

import pytest


@dataclass
class RetrievalReport:
    hit_rate: float
    recall: float
    mrr: float
    misses: list[tuple[str, list[str]]] = field(default_factory=list)


def _check(relevant: set[str], k: int) -> None:
    if not relevant:
        raise ValueError("relevant must not be empty")
    if k < 1:
        raise ValueError("k must be at least 1")


def hit_at_k(ranked: list[str], relevant: set[str], k: int) -> bool:
    _check(relevant, k)
    return any(doc in relevant for doc in ranked[:k])


def recall_at_k(ranked: list[str], relevant: set[str], k: int) -> float:
    _check(relevant, k)
    return len(set(ranked[:k]) & relevant) / len(relevant)


def reciprocal_rank(ranked: list[str], relevant: set[str], k: int) -> float:
    _check(relevant, k)
    for position, doc in enumerate(ranked[:k], start=1):
        if doc in relevant:
            return 1 / position
    return 0.0


def evaluate(
    retrieve: Callable[[str], list[str]],
    golden: list[tuple[str, set[str]]],
    k: int = 5,
) -> RetrievalReport:
    if not golden:
        raise ValueError("golden set is empty")
    hits = recalls = rrs = 0.0
    misses = []
    for question, relevant in golden:
        ranked = retrieve(question)
        hit = hit_at_k(ranked, relevant, k)
        hits += hit
        recalls += recall_at_k(ranked, relevant, k)
        rrs += reciprocal_rank(ranked, relevant, k)
        if not hit:
            misses.append((question, ranked[:k]))
    n = len(golden)
    return RetrievalReport(
        round(hits / n, 4), round(recalls / n, 4), round(rrs / n, 4), misses
    )


# --- Tests: don't edit below this line ---------------------------------------


def test_hit_at_k():
    assert hit_at_k(["a", "b", "c"], {"c"}, 3) is True
    assert hit_at_k(["a", "b", "c"], {"c"}, 2) is False
    assert hit_at_k([], {"c"}, 5) is False


def test_recall_at_k():
    assert recall_at_k(["a", "b", "c", "d"], {"a", "d", "z"}, 4) == pytest.approx(2 / 3)
    assert recall_at_k(["a", "b", "c", "d"], {"a", "d"}, 2) == 0.5
    assert recall_at_k(["a", "a", "a"], {"a", "b"}, 3) == 0.5  # duplicates count once


def test_reciprocal_rank():
    assert reciprocal_rank(["x", "a"], {"a"}, 5) == 0.5
    assert reciprocal_rank(["a"], {"a"}, 1) == 1.0
    assert reciprocal_rank(["x", "y", "a"], {"a"}, 2) == 0.0


@pytest.mark.parametrize("fn", [hit_at_k, recall_at_k, reciprocal_rank])
def test_validation(fn):
    with pytest.raises(ValueError):
        fn(["a"], set(), 3)
    with pytest.raises(ValueError):
        fn(["a"], {"a"}, 0)


GOLDEN = [
    ("refund timing", {"returns-2"}),
    ("ERR-4012", {"billing-2"}),
    ("locked account", {"account-1", "account-0"}),
    ("ship to Canada", {"shipping-1"}),
]
RESULTS = {
    "refund timing": ["returns-2", "returns-1", "billing-1"],
    "ERR-4012": ["billing-1", "billing-2", "returns-2"],
    "locked account": ["account-0", "account-2", "account-1"],
    "ship to Canada": ["shipping-0", "shipping-2", "returns-0", "shipping-1"],
}


def test_evaluate():
    asked = []

    def retrieve(question):
        asked.append(question)
        return RESULTS[question]

    report = evaluate(retrieve, GOLDEN, k=3)
    assert asked == [q for q, _ in GOLDEN]
    assert report.hit_rate == 0.75
    assert report.recall == 0.75
    assert report.mrr == round((1 + 0.5 + 1 + 0) / 4, 4)
    assert report.misses == [
        ("ship to Canada", ["shipping-0", "shipping-2", "returns-0"])
    ]


def test_evaluate_larger_k_finds_more():
    report = evaluate(RESULTS.get, GOLDEN, k=4)
    assert report.hit_rate == 1.0
    assert report.misses == []
    assert report.mrr == round((1 + 0.5 + 1 + 0.25) / 4, 4)


def test_evaluate_empty():
    with pytest.raises(ValueError):
        evaluate(RESULTS.get, [], k=3)
