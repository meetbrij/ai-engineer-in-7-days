"""P06 - Hybrid Search with Reciprocal Rank Fusion  [Easy]  - SOLUTION

Original problem (not from LeetCode).

Merge ranked result lists from different retrievers (keyword, vector...)
with weighted Reciprocal Rank Fusion, then use it for hybrid search.

rrf_fuse(rankings, k=60, weights=None, top_n=None) -> list[tuple[str, float]]
  - rankings: {"keyword": ["d3", "d1"], "vector": ["d1", "d7"]}, each list
    best first. Ranks start at 1.
  - Each document scores, summed over the lists it appears in:
        weight * 1 / (k + rank)
    weights maps a list name to its weight; names not in weights get 1.0.
    Raise ValueError if weights names a list that isn't in rankings, or if
    k < 1.
  - If a list contains the same id twice, only its first (best) position
    counts.
  - Return (id, score) pairs, highest score first, ties by id (alphabetical).
    Round scores to 6 decimals. top_n limits the length (None = all).

hybrid_search(query, retrievers, candidates=20, top_n=5, weights=None)
  - retrievers: {"keyword": fn, "vector": fn}, each fn(query, n) returning
    up to n ids, best first.
  - Call every retriever once with (query, candidates), fuse the results
    with rrf_fuse (default k), and return the top_n ids (just the ids).

Concepts: dictionaries, defaultdict, sorting with keys, functions as values.

Run the tests:
    uv run pytest day5_rag/solutions/p06_hybrid_rrf.py
"""

from collections import defaultdict
from collections.abc import Callable

import pytest


def rrf_fuse(
    rankings: dict[str, list[str]],
    k: int = 60,
    weights: dict[str, float] | None = None,
    top_n: int | None = None,
) -> list[tuple[str, float]]:
    if k < 1:
        raise ValueError("k must be at least 1")
    weights = weights or {}
    unknown = set(weights) - set(rankings)
    if unknown:
        raise ValueError(f"weights for unknown rankings: {sorted(unknown)}")
    scores: dict[str, float] = defaultdict(float)
    for name, ranking in rankings.items():
        weight = weights.get(name, 1.0)
        seen: set[str] = set()
        for rank, doc_id in enumerate(ranking, start=1):
            if doc_id in seen:
                continue
            seen.add(doc_id)
            scores[doc_id] += weight / (k + rank)
    fused = sorted(scores.items(), key=lambda item: (-item[1], item[0]))
    return [(doc_id, round(score, 6)) for doc_id, score in fused[:top_n]]


def hybrid_search(
    query: str,
    retrievers: dict[str, Callable[[str, int], list[str]]],
    candidates: int = 20,
    top_n: int = 5,
    weights: dict[str, float] | None = None,
) -> list[str]:
    rankings = {name: fn(query, candidates) for name, fn in retrievers.items()}
    return [doc_id for doc_id, _ in rrf_fuse(rankings, weights=weights, top_n=top_n)]


# --- Tests: don't edit below this line ---------------------------------------


def test_basic_fusion():
    result = rrf_fuse({"kw": ["a", "b", "c"], "vec": ["b", "c", "d"]})
    assert result == [
        ("b", round(1 / 62 + 1 / 61, 6)),
        ("c", round(1 / 63 + 1 / 62, 6)),
        ("a", round(1 / 61, 6)),
        ("d", round(1 / 63, 6)),
    ]


def test_single_list_keeps_order():
    assert [d for d, _ in rrf_fuse({"only": ["x", "y", "z"]})] == ["x", "y", "z"]


def test_small_k():
    assert rrf_fuse({"a": ["p", "q"]}, k=1) == [("p", 0.5), ("q", 0.333333)]


def test_weights():
    rankings = {"kw": ["code-doc", "other"], "vec": ["other", "code-doc"]}
    tied = rrf_fuse(rankings)
    assert tied[0][1] == tied[1][1]
    assert [d for d, _ in tied] == ["code-doc", "other"]  # tie -> alphabetical
    boosted = rrf_fuse(rankings, weights={"vec": 2.0})
    assert [d for d, _ in boosted] == ["other", "code-doc"]
    assert boosted[0][1] == round(2 / 61 + 1 / 62, 6)


def test_duplicates_count_once():
    assert rrf_fuse({"a": ["x", "x", "y"]}) == [
        ("x", round(1 / 61, 6)),
        ("y", round(1 / 63, 6)),
    ]


def test_top_n():
    assert len(rrf_fuse({"a": list("abcdef")}, top_n=2)) == 2
    assert rrf_fuse({}) == []


def test_errors():
    with pytest.raises(ValueError):
        rrf_fuse({"kw": ["a"]}, weights={"vector": 2.0})
    with pytest.raises(ValueError):
        rrf_fuse({"kw": ["a"]}, k=0)


def test_hybrid_search_calls_each_retriever_once():
    calls = []

    def keyword(query, n):
        calls.append(("keyword", query, n))
        return ["billing-2", "billing-0", "returns-2"][:n]

    def vector(query, n):
        calls.append(("vector", query, n))
        return ["billing-0", "returns-2", "account-1"][:n]

    result = hybrid_search(
        "ERR-4012?", {"keyword": keyword, "vector": vector}, candidates=10, top_n=2
    )
    assert result == ["billing-0", "returns-2"]
    assert calls == [("keyword", "ERR-4012?", 10), ("vector", "ERR-4012?", 10)]


def test_hybrid_search_weights():
    retrievers = {
        "keyword": lambda q, n: ["k1", "v1"],
        "vector": lambda q, n: ["v1", "k1"],
    }
    assert hybrid_search("q", retrievers, top_n=1, weights={"keyword": 3}) == ["k1"]
