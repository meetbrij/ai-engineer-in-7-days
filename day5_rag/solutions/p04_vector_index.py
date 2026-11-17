"""P04 - An In-Memory Vector Index  [Medium]  - SOLUTION

Original problem (not from LeetCode).

Build a tiny vector store with the same operations as Chroma: upsert,
search with metadata filters, and delete. It takes an embedding FUNCTION, so
tests can use a fake one and your app can use a real model.

    index = VectorIndex(embed)   # embed(list[str]) -> list[list[float]]
    index.add(["r1", "s1"], ["refund policy ...", "shipping times ..."],
              [{"source": "returns.md"}, {"source": "shipping.md"}])
    index.search("money back", k=3, where={"source": "returns.md"})

add(ids, texts, metadatas=None)
  - ids, texts (and metadatas, if given) must have the same length, else
    ValueError. Missing metadatas means {} for each item.
  - Call embed ONCE for all the texts (batching).
  - All vectors must have the same dimension as the vectors already in the
    index, else ValueError (and nothing is added).
  - Upsert: an id that already exists is replaced in place (keeps its
    position); new ids are appended.

search(query, k=3, where=None) -> list[Hit]
  - Embed the query, score every stored item whose metadata matches `where`
    (every key in where must equal the item's value), by cosine similarity.
  - Best first, ties in insertion order, at most k hits, score rounded to 4
    decimals. An empty index, or no matching item, gives [].

delete(where) -> int
  - Remove every item whose metadata matches `where`; return how many.

len(index) is the number of stored items.

Concepts: classes, callables as parameters, NumPy, upserts, filters.

Run the tests:
    uv run pytest day5_rag/solutions/p04_vector_index.py
"""

from collections.abc import Callable
from dataclasses import dataclass

import numpy as np
import pytest


@dataclass
class Hit:
    id: str
    text: str
    score: float
    metadata: dict


def _unit(vector) -> np.ndarray:
    v = np.asarray(vector, dtype=float)
    norm = np.linalg.norm(v)
    return v / norm if norm else v


def _matches(metadata: dict, where: dict | None) -> bool:
    return not where or all(metadata.get(k) == v for k, v in where.items())


class VectorIndex:
    def __init__(self, embed: Callable[[list[str]], list[list[float]]]):
        self.embed = embed
        self.ids: list[str] = []
        self.texts: list[str] = []
        self.metadatas: list[dict] = []
        self.vectors: list[np.ndarray] = []

    def add(
        self, ids: list[str], texts: list[str], metadatas: list[dict] | None = None
    ) -> None:
        metadatas = metadatas if metadatas is not None else [{} for _ in ids]
        if not len(ids) == len(texts) == len(metadatas):
            raise ValueError("ids, texts and metadatas must have the same length")
        if not ids:
            return
        vectors = [_unit(v) for v in self.embed(list(texts))]
        dims = {v.shape for v in vectors}
        if self.vectors:
            dims.add(self.vectors[0].shape)
        if len(dims) > 1:
            raise ValueError(f"inconsistent vector dimensions: {sorted(dims)}")
        for id_, text, meta, vec in zip(ids, texts, metadatas, vectors, strict=True):
            if id_ in self.ids:  # upsert: replace in place
                i = self.ids.index(id_)
                self.texts[i], self.metadatas[i], self.vectors[i] = text, meta, vec
            else:
                self.ids.append(id_)
                self.texts.append(text)
                self.metadatas.append(meta)
                self.vectors.append(vec)

    def search(self, query: str, k: int = 3, where: dict | None = None) -> list[Hit]:
        rows = [i for i, meta in enumerate(self.metadatas) if _matches(meta, where)]
        if not rows:
            return []
        q = _unit(self.embed([query])[0])
        scores = np.stack([self.vectors[i] for i in rows]) @ q
        order = np.argsort(-scores, kind="stable")[:k]
        return [
            Hit(
                self.ids[rows[j]],
                self.texts[rows[j]],
                round(float(scores[j]), 4),
                self.metadatas[rows[j]],
            )
            for j in order
        ]

    def delete(self, where: dict) -> int:
        keep = [i for i, meta in enumerate(self.metadatas) if not _matches(meta, where)]
        removed = len(self.ids) - len(keep)
        self.ids = [self.ids[i] for i in keep]
        self.texts = [self.texts[i] for i in keep]
        self.metadatas = [self.metadatas[i] for i in keep]
        self.vectors = [self.vectors[i] for i in keep]
        return removed

    def __len__(self) -> int:
        return len(self.ids)


# --- Tests: don't edit below this line ---------------------------------------

VOCAB = ["refund", "shipping", "password", "plan", "days", "card"]


class FakeEmbed:
    """Counts vocabulary words: a crude but predictable embedding."""

    def __init__(self, dims: int = len(VOCAB)):
        self.calls: list[list[str]] = []
        self.dims = dims

    def __call__(self, texts: list[str]) -> list[list[float]]:
        self.calls.append(list(texts))
        return [[t.lower().split().count(w) for w in VOCAB][: self.dims] for t in texts]


DOCS = {
    "r1": ("refund in 5 days", {"source": "returns.md"}),
    "r2": ("refund shipping costs", {"source": "returns.md"}),
    "s1": ("shipping takes 3 days", {"source": "shipping.md"}),
    "a1": ("reset your password", {"source": "account.md"}),
}


@pytest.fixture
def index():
    embed = FakeEmbed()
    idx = VectorIndex(embed)
    idx.add(
        list(DOCS),
        [text for text, _ in DOCS.values()],
        [meta for _, meta in DOCS.values()],
    )
    return idx


def test_add_embeds_once(index):
    assert len(index) == 4
    assert index.embed.calls == [[text for text, _ in DOCS.values()]]


def test_search_ranks_by_cosine(index):
    hits = index.search("refund days", k=2)
    assert [(h.id, h.score) for h in hits] == [("r1", 1.0), ("r2", 0.5)]
    assert hits[0].text == "refund in 5 days"
    assert hits[0].metadata == {"source": "returns.md"}


def test_search_ties_keep_insertion_order(index):
    hits = index.search("shipping", k=4)
    assert [h.id for h in hits[:2]] == ["r2", "s1"]
    assert hits[0].score == hits[1].score == 0.7071


def test_where_filter(index):
    hits = index.search("shipping", k=5, where={"source": "shipping.md"})
    assert [h.id for h in hits] == ["s1"]
    assert index.search("shipping", where={"source": "nope.md"}) == []


def test_empty_index():
    assert VectorIndex(FakeEmbed()).search("refund") == []


def test_upsert_replaces_in_place(index):
    index.add(["r1"], ["reset password card"], [{"source": "account.md"}])
    assert len(index) == 4
    hits = index.search("password", k=1)
    assert (hits[0].id, hits[0].text) == ("a1", "reset your password")
    assert [h.id for h in index.search("card", k=4)][0] == "r1"
    assert index.search("card", k=1, where={"source": "account.md"})[0].id == "r1"


def test_metadatas_default_to_empty():
    idx = VectorIndex(FakeEmbed())
    idx.add(["x"], ["plan"])
    assert idx.search("plan")[0].metadata == {}


def test_length_mismatch(index):
    with pytest.raises(ValueError):
        index.add(["a", "b"], ["only one text"])
    with pytest.raises(ValueError):
        index.add(["a"], ["text"], [{}, {}])


def test_dimension_mismatch_adds_nothing(index):
    index.embed.dims = 3
    with pytest.raises(ValueError):
        index.add(["new"], ["refund"])
    assert len(index) == 4


def test_delete(index):
    assert index.delete({"source": "returns.md"}) == 2
    assert len(index) == 2
    assert [h.id for h in index.search("refund shipping", k=5)] == ["s1", "a1"]
    assert index.delete({"source": "returns.md"}) == 0
