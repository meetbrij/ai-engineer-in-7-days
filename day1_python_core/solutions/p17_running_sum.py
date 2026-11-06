"""P17 - Running Sum  [Easy]  - SOLUTION

Based on LeetCode 1480: https://leetcode.com/problems/running-sum-of-1d-array/

Write TWO versions of the running (cumulative) sum:

1. running_sum(nums) returns a list where item i = nums[0] + ... + nums[i].
2. running_sum_iter(nums) is a GENERATOR that yields the same values one at
   a time (use `yield`, no list).

Examples:
    running_sum([1, 2, 3, 4])            -> [1, 3, 6, 10]
    list(running_sum_iter([3, 1, 2]))    -> [3, 4, 6]

Concepts: accumulator pattern, generators. The generator version is what
you'd use for a huge or never-ending stream of values.

Run the tests:
    uv run pytest day1_python_core/solutions/p17_running_sum.py
"""

import inspect


def running_sum(nums: list[int]) -> list[int]:
    result = []
    total = 0
    for n in nums:
        total += n
        result.append(total)
    return result


def running_sum_iter(nums: list[int]):
    total = 0
    for n in nums:
        total += n
        yield total  # produce one value, pause until asked for the next


# --- Tests: don't edit below this line ---------------------------------------


def test_list_version():
    assert running_sum([1, 2, 3, 4]) == [1, 3, 6, 10]
    assert running_sum([1, 1, 1, 1, 1]) == [1, 2, 3, 4, 5]
    assert running_sum([3, 1, 2, 10, 1]) == [3, 4, 6, 16, 17]
    assert running_sum([]) == []


def test_generator_version():
    gen = running_sum_iter([3, 1, 2])
    assert inspect.isgenerator(gen), "use yield to make a generator"
    assert next(gen) == 3
    assert list(gen) == [4, 6]  # continues where it paused


def test_generator_is_lazy():
    gen = running_sum_iter(range(10**12))  # far too big for a list
    assert [next(gen) for _ in range(4)] == [0, 1, 3, 6]
