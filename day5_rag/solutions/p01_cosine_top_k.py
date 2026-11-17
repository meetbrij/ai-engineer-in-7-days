"""P01 - Cosine Similarity and Top-k  [Easy]  - SOLUTION

Original problem (not from LeetCode).

Vector search starts with three small functions. Use NumPy (no Python
loops over the rows in top_k).

cosine_similarity(a, b) -> float
    a and b are lists or 1-D arrays. Raise ValueError if their shapes differ.
    If either vector is all zeros, return 0.0 (instead of dividing by zero).

normalize_rows(matrix) -> np.ndarray
    Return a NEW float array where every row has length 1. Rows that are all
    zeros stay all zeros. Don't modify the input.

top_k(query, matrix, k) -> list[tuple[int, float]]
    The k rows most similar to query by cosine similarity, as
    (row_index, score) pairs, best first. Scores are rounded to 4 decimals.
    Ties keep the lower row index first. If k is larger than the number of
    rows, return all rows. Raise ValueError if k < 1.

Concepts: NumPy arrays, np.linalg.norm, matrix @ vector, np.argsort.

Run the tests:
    uv run pytest day5_rag/solutions/p01_cosine_top_k.py
"""

import numpy as np
import pytest


def cosine_similarity(a, b) -> float:
    a = np.asarray(a, dtype=float)
    b = np.asarray(b, dtype=float)
    if a.shape != b.shape:
        raise ValueError(f"shape mismatch: {a.shape} vs {b.shape}")
    norm_a, norm_b = np.linalg.norm(a), np.linalg.norm(b)
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return float(a @ b / (norm_a * norm_b))


def normalize_rows(matrix) -> np.ndarray:
    m = np.asarray(matrix, dtype=float)
    norms = np.linalg.norm(m, axis=1, keepdims=True)
    # divide only where the norm isn't zero; zero rows stay zero
    return np.divide(m, norms, out=np.zeros_like(m), where=norms != 0)


def top_k(query, matrix, k: int) -> list[tuple[int, float]]:
    if k < 1:
        raise ValueError("k must be at least 1")
    rows = normalize_rows(matrix)
    q = np.asarray(query, dtype=float)
    norm = np.linalg.norm(q)
    if norm:
        q = q / norm
    scores = rows @ q
    order = np.argsort(-scores, kind="stable")[:k]  # stable: ties keep row order
    return [(int(i), round(float(scores[i]), 4)) for i in order]


# --- Tests: don't edit below this line ---------------------------------------


def test_cosine_basic():
    assert cosine_similarity([1, 0], [0, 1]) == pytest.approx(0.0)
    assert cosine_similarity([1, 2, 3], [2, 4, 6]) == pytest.approx(1.0)
    assert cosine_similarity([1, 1], [-1, -1]) == pytest.approx(-1.0)
    assert cosine_similarity([3, 4], [4, 3]) == pytest.approx(0.96)


def test_cosine_returns_plain_float():
    assert type(cosine_similarity(np.array([1.0, 2.0]), np.array([2.0, 1.0]))) is float


def test_cosine_zero_vector():
    assert cosine_similarity([0, 0], [1, 2]) == 0.0


def test_cosine_shape_mismatch():
    with pytest.raises(ValueError):
        cosine_similarity([1, 2], [1, 2, 3])


def test_normalize_rows():
    m = np.array([[3.0, 4.0], [0.0, 0.0], [0.0, 2.0]])
    out = normalize_rows(m)
    assert out.tolist() == [[0.6, 0.8], [0.0, 0.0], [0.0, 1.0]]
    assert m.tolist() == [[3.0, 4.0], [0.0, 0.0], [0.0, 2.0]]  # input unchanged


def test_normalize_accepts_lists_of_ints():
    assert normalize_rows([[0, 5]]).tolist() == [[0.0, 1.0]]


MATRIX = [
    [1, 0, 0],  # 0
    [1, 1, 0],  # 1
    [0, 1, 0],  # 2
    [0, 0, 1],  # 3
    [2, 2, 0],  # 4: same direction as row 1
]


def test_top_k_order_and_scores():
    assert top_k([1, 0, 0], MATRIX, 3) == [(0, 1.0), (1, 0.7071), (4, 0.7071)]


def test_top_k_ties_keep_lower_index():
    result = top_k([1, 1, 0], MATRIX, 2)
    assert result == [(1, 1.0), (4, 1.0)]


def test_top_k_more_than_rows():
    result = top_k([0, 0, 1], MATRIX, 10)
    assert len(result) == 5
    assert result[0] == (3, 1.0)


def test_top_k_types():
    index, score = top_k(np.array([0.0, 1.0, 0.0]), np.array(MATRIX), 1)[0]
    assert (type(index), type(score)) == (int, float)
    assert index == 2


def test_top_k_invalid_k():
    with pytest.raises(ValueError):
        top_k([1, 0, 0], MATRIX, 0)
