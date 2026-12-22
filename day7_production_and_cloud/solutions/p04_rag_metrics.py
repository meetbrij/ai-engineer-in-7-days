r"""P04 - RAG Metrics: Context and Citations  [Medium]  - SOLUTION

Original problem (not from LeetCode).

Score the two halves of a RAG answer separately: did retrieval find the
right chunks, and does the answer cite them?

context_precision(retrieved, relevant) -> float
  How high the relevant chunks are ranked (the Ragas-style definition):
  the mean of precision@k over every position k (1-based) that holds a
  relevant chunk, where precision@k = relevant chunks in the top k / k.
  0.0 if no relevant chunk was retrieved. Rounded to 4 decimals.
      retrieved ["a", "x", "b"], relevant {"a", "b"}
      -> (1/1 + 2/3) / 2 = 0.8333

context_recall(retrieved, relevant) -> float
  Share of the relevant chunks that were retrieved, rounded to 4.
  ValueError if relevant is empty.

citation_check(answer, retrieved_ids) -> CitationReport
  Answers cite chunks as [chunk-id]: letters, digits, "_" and "-".
  - Split the answer into sentences after ".", "!" or "?" followed by
    whitespace (re.split(r"(?<=[.!?])\s+", ...)); ignore empty pieces.
  - A sentence is cited if it contains at least one citation whose id is in
    retrieved_ids.
  - uncited: the sentences (stripped) without a valid citation, in order.
  - invalid: cited ids that are NOT in retrieved_ids, unique, in order of
    first appearance (invented sources).
  - score = cited sentences / sentences, rounded to 4; 0.0 for an empty
    answer.

Concepts: ranking metrics, regex, measuring groundedness without an LLM.

Run the tests:
    uv run pytest day7_production_and_cloud/solutions/p04_rag_metrics.py
"""

import re
from dataclasses import dataclass, field

import pytest

CITATION = re.compile(r"\[([\w-]+)\]")


@dataclass
class CitationReport:
    sentences: int
    cited: int
    score: float
    uncited: list[str] = field(default_factory=list)
    invalid: list[str] = field(default_factory=list)


def context_precision(retrieved: list[str], relevant: set[str]) -> float:
    hits = 0
    precisions = []
    for k, chunk_id in enumerate(retrieved, start=1):
        if chunk_id in relevant:
            hits += 1
            precisions.append(hits / k)
    return round(sum(precisions) / len(precisions), 4) if precisions else 0.0


def context_recall(retrieved: list[str], relevant: set[str]) -> float:
    if not relevant:
        raise ValueError("relevant must not be empty")
    return round(len(relevant & set(retrieved)) / len(relevant), 4)


def citation_check(answer: str, retrieved_ids: list[str]) -> CitationReport:
    known = set(retrieved_ids)
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", answer) if s.strip()]
    uncited: list[str] = []
    invalid: list[str] = []
    cited = 0
    for sentence in sentences:
        ids = CITATION.findall(sentence)
        for chunk_id in ids:
            if chunk_id not in known and chunk_id not in invalid:
                invalid.append(chunk_id)
        if any(chunk_id in known for chunk_id in ids):
            cited += 1
        else:
            uncited.append(sentence)
    score = round(cited / len(sentences), 4) if sentences else 0.0
    return CitationReport(len(sentences), cited, score, uncited, invalid)


# --- Tests: don't edit below this line ---------------------------------------


def test_context_precision():
    assert context_precision(["a", "x", "b"], {"a", "b"}) == 0.8333
    assert context_precision(["a", "b", "x"], {"a", "b"}) == 1.0
    assert context_precision(["x", "y", "a"], {"a"}) == 0.3333
    assert context_precision(["x", "y"], {"a"}) == 0.0
    assert context_precision([], {"a"}) == 0.0


def test_ranking_matters_for_precision_not_recall():
    early, late = ["a", "x", "y"], ["x", "y", "a"]
    assert context_recall(early, {"a"}) == context_recall(late, {"a"}) == 1.0
    assert context_precision(early, {"a"}) > context_precision(late, {"a"})


def test_context_recall():
    assert context_recall(["a", "x"], {"a", "b", "c"}) == 0.3333
    with pytest.raises(ValueError):
        context_recall(["a"], set())


def test_citation_check():
    answer = (
        "Refunds take 5 business days [returns-2]. "
        "Shipping is free [shipping-9]! "
        "Contact us any time. "
        "Express costs 9.99 [shipping-0][returns-2]?"
    )
    report = citation_check(answer, ["returns-2", "shipping-0"])
    assert (report.sentences, report.cited, report.score) == (4, 2, 0.5)
    assert report.uncited == ["Shipping is free [shipping-9]!", "Contact us any time."]
    assert report.invalid == ["shipping-9"]


def test_citation_check_all_cited():
    report = citation_check("A [c1]. B [c1].", ["c1"])
    assert (report.score, report.uncited, report.invalid) == (1.0, [], [])


def test_citation_check_empty():
    assert citation_check("   ", ["c1"]) == CitationReport(0, 0, 0.0, [], [])
