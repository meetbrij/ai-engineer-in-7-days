"""P10 - Two Sum  [Easy]  - SOLUTION

Based on LeetCode 1: https://leetcode.com/problems/two-sum/

Given a list of integers and a target, return the indices [i, j] (i < j)
of the two numbers that add up to target. There is exactly one answer, and
you may not use the same element twice.

The obvious nested loop is O(n²). Aim for O(n): walk the list once and keep
a dict of {value: index} for the numbers you've already seen.

Examples:
    two_sum([2, 7, 11, 15], 9) -> [0, 1]
    two_sum([3, 2, 4], 6)      -> [1, 2]

Concepts: dict lookups, enumerate.

Run the tests:
    uv run pytest day1_python_core/solutions/p10_two_sum.py
"""


def two_sum(nums: list[int], target: int) -> list[int]:
    seen = {}  # value -> index
    for i, num in enumerate(nums):
        complement = target - num
        if complement in seen:  # O(1) dict lookup replaces the inner loop
            return [seen[complement], i]
        seen[num] = i
    return []  # unreachable when exactly one answer exists


# --- Tests: don't edit below this line ---------------------------------------


def test_examples():
    assert two_sum([2, 7, 11, 15], 9) == [0, 1]
    assert two_sum([3, 2, 4], 6) == [1, 2]
    assert two_sum([3, 3], 6) == [0, 1]


def test_negatives():
    assert two_sum([-3, 4, 3, 90], 0) == [0, 2]


def test_large_input():
    nums = list(range(100_000))
    assert two_sum(nums, 199_997) == [99_998, 99_999]
