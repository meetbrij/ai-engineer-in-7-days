"""P08 - Batched, Cached Embeddings  [Medium]  - SOLUTION

Original problem (not from LeetCode).

Re-indexing calls the embeddings API for every chunk. Most chunks haven't
changed since last time, so cache their vectors, and send the rest in
batches.

    embedder = CachedEmbedder(client, model="nomic-embed-text", batch_size=64)
    vectors = embedder.embed(["chunk one", "chunk two", ...])

CachedEmbedder(client, model, batch_size=64)
  - client is an openai.OpenAI client. Raise ValueError if batch_size < 1.
  - api_calls: how many embeddings requests were sent so far.
  - len(embedder): how many vectors are cached.

embed(texts) -> list[list[float]]
  - Returns one vector per text, in the same order as texts.
  - Cache key: sha256 of f"{model}\n{text}" (hex). The model is part of the
    key because vectors from different models aren't comparable.
  - Only texts NOT already cached are sent. A text that appears several
    times in one call is sent once.
  - Send them in batches of at most batch_size, in first-seen order, with
    client.embeddings.create(model=..., input=batch, encoding_format="float").
  - The API returns items with an `index` field. Don't assume they come
    back in order: put each embedding back by its index.
  - embed([]) returns [] without calling the API.

Concepts: hashlib, dict caches, batching with slices, the embeddings API.

Run the tests:
    uv run pytest day5_rag/solutions/p08_embed_with_cache.py
"""

import hashlib
import json

import httpx
import pytest
from openai import OpenAI


class CachedEmbedder:
    def __init__(self, client: OpenAI, model: str, batch_size: int = 64):
        if batch_size < 1:
            raise ValueError("batch_size must be at least 1")
        self.client = client
        self.model = model
        self.batch_size = batch_size
        self.api_calls = 0
        self._cache: dict[str, list[float]] = {}

    def _key(self, text: str) -> str:
        return hashlib.sha256(f"{self.model}\n{text}".encode()).hexdigest()

    def embed(self, texts: list[str]) -> list[list[float]]:
        # dict.fromkeys keeps first-seen order and drops duplicates
        missing = [t for t in dict.fromkeys(texts) if self._key(t) not in self._cache]
        for start in range(0, len(missing), self.batch_size):
            batch = missing[start : start + self.batch_size]
            response = self.client.embeddings.create(
                model=self.model, input=batch, encoding_format="float"
            )
            self.api_calls += 1
            for item in response.data:
                self._cache[self._key(batch[item.index])] = item.embedding
        return [self._cache[self._key(t)] for t in texts]

    def __len__(self) -> int:
        return len(self._cache)


# --- Tests: don't edit below this line ---------------------------------------


def fake_client(handler) -> OpenAI:
    """An OpenAI client whose requests go to handler(path, body) -> httpx.Response."""

    def transport(request: httpx.Request) -> httpx.Response:
        return handler(request.url.path, json.loads(request.content))

    return OpenAI(
        base_url="https://fake.local/v1",
        api_key="test",
        max_retries=0,
        http_client=httpx.Client(transport=httpx.MockTransport(transport)),
    )


def vector_for(text: str) -> list[float]:
    return [float(len(text)), float(text.count("a"))]


class FakeEmbeddingsServer:
    def __init__(self, reverse: bool = False):
        self.requests: list[dict] = []
        self.reverse = reverse

    def __call__(self, path: str, body: dict) -> httpx.Response:
        assert path.endswith("/embeddings")
        self.requests.append(body)
        data = [
            {"object": "embedding", "index": i, "embedding": vector_for(text)}
            for i, text in enumerate(body["input"])
        ]
        if self.reverse:
            data.reverse()
        return httpx.Response(
            200,
            json={
                "object": "list",
                "data": data,
                "model": body["model"],
                "usage": {"prompt_tokens": 1, "total_tokens": 1},
            },
        )


def make(batch_size=64, reverse=False, model="emb-1"):
    server = FakeEmbeddingsServer(reverse=reverse)
    return CachedEmbedder(fake_client(server), model, batch_size), server


def test_embeds_in_order():
    embedder, server = make()
    texts = ["banana", "kiwi", "papaya"]
    assert embedder.embed(texts) == [vector_for(t) for t in texts]
    assert embedder.api_calls == 1
    assert server.requests[0]["input"] == texts
    assert server.requests[0]["model"] == "emb-1"
    assert server.requests[0]["encoding_format"] == "float"


def test_cache_hits_skip_the_api():
    embedder, server = make()
    embedder.embed(["a", "b"])
    assert embedder.embed(["b", "c", "a"]) == [vector_for(t) for t in ["b", "c", "a"]]
    assert [r["input"] for r in server.requests] == [["a", "b"], ["c"]]
    assert len(embedder) == 3
    embedder.embed(["a", "c"])
    assert embedder.api_calls == 2


def test_duplicates_sent_once():
    embedder, server = make()
    result = embedder.embed(["x", "y", "x", "x"])
    assert server.requests[0]["input"] == ["x", "y"]
    assert result == [vector_for(t) for t in ["x", "y", "x", "x"]]


def test_batches():
    embedder, server = make(batch_size=2)
    texts = [f"t{i}" for i in range(5)]
    embedder.embed(texts)
    assert [r["input"] for r in server.requests] == [["t0", "t1"], ["t2", "t3"], ["t4"]]
    assert embedder.api_calls == 3


def test_out_of_order_response():
    embedder, _ = make(reverse=True)
    texts = ["aaa", "b", "cc"]
    assert embedder.embed(texts) == [vector_for(t) for t in texts]


def test_empty_input():
    embedder, server = make()
    assert embedder.embed([]) == []
    assert server.requests == []


def test_cache_key_includes_model():
    server = FakeEmbeddingsServer()
    client = fake_client(server)
    one, two = CachedEmbedder(client, "m1"), CachedEmbedder(client, "m2")
    key = hashlib.sha256(b"m1\nhello").hexdigest()
    one.embed(["hello"])
    assert key in one._cache
    two.embed(["hello"])
    assert [r["model"] for r in server.requests] == ["m1", "m2"]


def test_invalid_batch_size():
    with pytest.raises(ValueError):
        make(batch_size=0)
