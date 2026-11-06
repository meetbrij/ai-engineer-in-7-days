"""P11 - Contains Duplicate  [Easy]  - SOLUTION

Based on LeetCode 217: https://leetcode.com/problems/contains-duplicate/

Return True if any value appears at least twice in the list.

Examples:
    contains_duplicate([1, 2, 3, 1]) -> True
    contains_duplicate([1, 2, 3, 4]) -> False

Try both: a loop with a `seen` set that exits early, and a one-liner
comparing len(set(...)) with len(...).

Concepts: sets, membership in O(1).

Run the tests:
    uv run pytest day1_python_core/solutions/p11_contains_duplicate.py
"""


def contains_duplicate(nums: list[int]) -> bool:
    seen = set()
    for n in nums:
        if n in seen:
            return True  # exit early on the first repeat
        seen.add(n)
    return False


def contains_duplicate_one_liner(nums: list[int]) -> bool:
    return len(set(nums)) != len(nums)


# --- Tests: don't edit below this line ---------------------------------------


def test_examples():
    assert contains_duplicate([1, 2, 3, 1]) is True
    assert contains_duplicate([1, 2, 3, 4]) is False
    assert contains_duplicate([1, 1, 1, 3, 3, 4, 3, 2, 4, 2]) is True


def test_edges():
    assert contains_duplicate([]) is False
    assert contains_duplicate([42]) is False
