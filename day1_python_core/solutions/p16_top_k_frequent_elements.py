"""P16 - Top K Frequent Elements  [Medium]  - SOLUTION

Based on LeetCode 347: https://leetcode.com/problems/top-k-frequent-elements/

Return the k most frequent values in nums (any order). The answer is
guaranteed to be unique.

Examples:
    top_k_frequent([1, 1, 1, 2, 2, 3], 2) -> [1, 2]
    top_k_frequent([1], 1)                -> [1]

Approach: count with a dict, then sort the keys by their count
(sorted(counts, key=counts.get, reverse=True)) and take the first k.
Stretch: Counter.most_common(k), or "bucket sort" for O(n).

Concepts: counting, sorting with key=, slicing.

Run the tests:
    uv run pytest day1_python_core/solutions/p16_top_k_frequent_elements.py
"""


def top_k_frequent(nums: list[int], k: int) -> list[int]:
    counts = {}
    for n in nums:
        counts[n] = counts.get(n, 0) + 1
    by_frequency = sorted(counts, key=counts.get, reverse=True)
    return by_frequency[:k]


# --- Tests: don't edit below this line ---------------------------------------


def test_examples():
    assert sorted(top_k_frequent([1, 1, 1, 2, 2, 3], 2)) == [1, 2]
    assert top_k_frequent([1], 1) == [1]


def test_more():
    assert sorted(top_k_frequent([4, 4, 5, 5, 5, 6, 6, 6, 6, 7], 3)) == [4, 5, 6]
    assert top_k_frequent([-1, -1, 2], 1) == [-1]
