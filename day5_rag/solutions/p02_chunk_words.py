"""P02 - Chunk Text by Words with Overlap  [Easy]  - SOLUTION

Original problem (not from LeetCode).

Split a document into fixed-size chunks of words, where each chunk repeats
the last `overlap` words of the previous one.

    chunk_words(text, size, overlap) -> list[Chunk]

Chunk(index, text, start, end): `start` and `end` are word positions in the
original text, `end` exclusive (like a slice), and `index` counts from 0.

Rules:
  - Raise ValueError if size < 1, or overlap < 0, or overlap >= size
    (otherwise the loop would never move forward).
  - Words are separated by any whitespace; a chunk's text joins its words
    with single spaces. Empty or blank text gives [].
  - Each chunk starts `size - overlap` words after the previous one.
  - Stop as soon as a chunk reaches the end of the text: never emit a chunk
    that is entirely inside the previous one.

    chunk_words("a b c d e f g", size=3, overlap=1)
    -> a b c (0-3), c d e (2-5), e f g (4-7)

Concepts: loops with a moving window, slicing, input validation, dataclasses.

Run the tests:
    uv run pytest day5_rag/solutions/p02_chunk_words.py
"""

from dataclasses import dataclass

import pytest


@dataclass
class Chunk:
    index: int
    text: str
    start: int
    end: int


def chunk_words(text: str, size: int, overlap: int) -> list[Chunk]:
    if size < 1:
        raise ValueError("size must be at least 1")
    if not 0 <= overlap < size:
        raise ValueError("overlap must be >= 0 and smaller than size")
    words = text.split()
    chunks: list[Chunk] = []
    start = 0
    while start < len(words):
        end = min(start + size, len(words))
        chunks.append(Chunk(len(chunks), " ".join(words[start:end]), start, end))
        if end == len(words):  # reached the end: anything more would be a repeat
            break
        start += size - overlap
    return chunks


# --- Tests: don't edit below this line ---------------------------------------


def texts(chunks):
    return [c.text for c in chunks]


def test_docstring_example():
    chunks = chunk_words("a b c d e f g", size=3, overlap=1)
    assert texts(chunks) == ["a b c", "c d e", "e f g"]
    assert [(c.index, c.start, c.end) for c in chunks] == [
        (0, 0, 3),
        (1, 2, 5),
        (2, 4, 7),
    ]


def test_no_redundant_last_chunk():
    text = "one two three four five six seven eight nine ten"
    assert texts(chunk_words(text, size=5, overlap=2)) == [
        "one two three four five",
        "four five six seven eight",
        "seven eight nine ten",
    ]


def test_no_overlap():
    assert texts(chunk_words("a b c d e", size=2, overlap=0)) == ["a b", "c d", "e"]


def test_text_shorter_than_size():
    assert chunk_words("just three words", size=100, overlap=10) == [
        Chunk(0, "just three words", 0, 3)
    ]


def test_whitespace_is_normalised():
    chunks = chunk_words("  Refunds\n take\t5   days.\n\n", size=10, overlap=0)
    assert texts(chunks) == ["Refunds take 5 days."]


@pytest.mark.parametrize("text", ["", "   ", "\n\t"])
def test_empty(text):
    assert chunk_words(text, size=3, overlap=1) == []


@pytest.mark.parametrize(("size", "overlap"), [(0, 0), (3, 3), (3, 5), (3, -1)])
def test_invalid_parameters(size, overlap):
    with pytest.raises(ValueError):
        chunk_words("a b c", size=size, overlap=overlap)


def test_every_word_covered_and_overlap_respected():
    words = [f"w{i}" for i in range(103)]
    chunks = chunk_words(" ".join(words), size=20, overlap=5)
    covered = set()
    for c in chunks:
        assert c.text.split() == words[c.start : c.end]
        covered.update(range(c.start, c.end))
    assert covered == set(range(103))
    for prev, nxt in zip(chunks, chunks[1:], strict=False):
        assert prev.end - nxt.start == 5
    assert chunks[-1].end == 103
