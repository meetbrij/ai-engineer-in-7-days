"""P05 - BM25 Keyword Search  [Medium]  - SOLUTION

Original problem (not from LeetCode).

Implement BM25, the ranking function behind most keyword search engines
(see the formula in the README, section 6).

tokenize(text) -> list[str]
    Lower-case, then find runs of letters and digits, allowing inner hyphens
    so codes survive: r"[a-z0-9]+(?:-[a-z0-9]+)*".
    "ERR-4012: Card declined!" -> ["err-4012", "card", "declined"]

BM25(docs, k1=1.5, b=0.75)
    Raise ValueError for an empty list of docs. Tokenize each doc once, in
    __init__, and precompute what you need (document frequencies, lengths,
    the average length).

  idf(term) -> float
      ln(1 + (N - n + 0.5) / (n + 0.5)), N = number of docs, n = number of
      docs containing the term. (Always positive, highest for rare terms.)

  score(query, i) -> float
      Sum over the DISTINCT query tokens t:
      idf(t) * tf * (k1 + 1) / (tf + k1 * (1 - b + b * len_i / avg_len))
      tf = how many times t appears in doc i, len_i = number of tokens in
      doc i. Terms that don't appear add 0.

  search(query, k=3) -> list[tuple[int, float]]
      (doc_index, score) for docs with score > 0, best first, ties by lower
      index, scores rounded to 4 decimals, at most k results.

Concepts: Counter, math.log, precomputation, the BM25 formula.

Run the tests:
    uv run pytest day5_rag/solutions/p05_bm25.py
"""

import math
import re
from collections import Counter

import pytest

TOKEN = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")


def tokenize(text: str) -> list[str]:
    return TOKEN.findall(text.lower())


class BM25:
    def __init__(self, docs: list[str], k1: float = 1.5, b: float = 0.75):
        if not docs:
            raise ValueError("need at least one document")
        self.k1, self.b = k1, b
        self.term_counts = [Counter(tokenize(doc)) for doc in docs]
        self.lengths = [sum(tc.values()) for tc in self.term_counts]
        self.avg_len = sum(self.lengths) / len(docs)
        self.doc_freq: Counter[str] = Counter()
        for tc in self.term_counts:
            self.doc_freq.update(tc.keys())  # each doc counts once per term

    def idf(self, term: str) -> float:
        n_docs, n = len(self.term_counts), self.doc_freq[term]
        return math.log(1 + (n_docs - n + 0.5) / (n + 0.5))

    def score(self, query: str, i: int) -> float:
        tc, length = self.term_counts[i], self.lengths[i]
        norm = self.k1 * (1 - self.b + self.b * length / self.avg_len)
        total = 0.0
        for term in set(tokenize(query)):
            tf = tc[term]
            if tf:
                total += self.idf(term) * tf * (self.k1 + 1) / (tf + norm)
        return total

    def search(self, query: str, k: int = 3) -> list[tuple[int, float]]:
        scored = [(i, self.score(query, i)) for i in range(len(self.term_counts))]
        scored = [(i, s) for i, s in scored if s > 0]
        scored.sort(key=lambda pair: (-pair[1], pair[0]))
        return [(i, round(s, 4)) for i, s in scored[:k]]


# --- Tests: don't edit below this line ---------------------------------------

DOCS = [
    "ERR-4012 means the card was declined by your bank",  # 0
    "ERR-4090 means the card has expired",  # 1
    "Refunds go back to the card within 5 days",  # 2
    "Standard delivery takes 3 to 5 days",  # 3
]


def test_tokenize():
    assert tokenize("ERR-4012: Card declined!") == ["err-4012", "card", "declined"]
    assert tokenize("  3-5 days, e-mail -dash- ") == ["3-5", "days", "e-mail", "dash"]
    assert tokenize("") == []


def test_empty_corpus():
    with pytest.raises(ValueError):
        BM25([])


def test_idf():
    bm = BM25(DOCS)
    assert bm.idf("err-4012") == pytest.approx(math.log(1 + 3.5 / 1.5))
    assert bm.idf("card") == pytest.approx(math.log(1 + 1.5 / 3.5))
    assert bm.idf("unknown") > bm.idf("err-4012") > bm.idf("card")


def test_score_value():
    bm = BM25(DOCS)
    # doc 1 has 6 tokens; average length is (9 + 6 + 9 + 7) / 4 = 7.75
    norm = 1.5 * (1 - 0.75 + 0.75 * 6 / 7.75)
    expected = math.log(1 + 3.5 / 1.5) * 2.5 / (1 + norm)
    assert bm.score("err-4090", 1) == pytest.approx(expected)
    assert bm.score("err-4090", 0) == 0.0


def test_duplicate_query_terms_count_once():
    bm = BM25(DOCS)
    assert bm.score("card card card", 2) == pytest.approx(bm.score("card", 2))


def test_exact_code_wins():
    bm = BM25(DOCS)
    assert bm.search("what does ERR-4012 mean?", k=1)[0][0] == 0


def test_search_order_and_filtering():
    bm = BM25(DOCS)
    results = bm.search("card days", k=10)
    assert [i for i, _ in results] == [2, 3, 1, 0]
    assert all(score > 0 for _, score in results)
    assert results == sorted(results, key=lambda r: -r[1])
    assert bm.search("pizza") == []


def test_search_rounding_and_k():
    bm = BM25(DOCS)
    results = bm.search("card", k=2)
    assert len(results) == 2
    assert all(score == round(score, 4) for _, score in results)


def test_length_normalisation():
    docs = ["refund", "refund " + "filler " * 20]
    assert BM25(docs, b=0.75).score("refund", 0) > BM25(docs, b=0.75).score("refund", 1)
    assert BM25(docs, b=0.0).score("refund", 0) == pytest.approx(
        BM25(docs, b=0.0).score("refund", 1)
    )
