"""P04 - Fizz Buzz  [Easy]  - SOLUTION

Based on LeetCode 412: https://leetcode.com/problems/fizz-buzz/

Return a list of strings for 1..n where each item is:
    "FizzBuzz" if i is divisible by 3 and 5
    "Fizz"     if i is divisible by 3
    "Buzz"     if i is divisible by 5
    str(i)     otherwise

Example:
    fizz_buzz(5) -> ["1", "2", "Fizz", "4", "Buzz"]

Concepts: if/elif/else (branch order matters!), %, range, list.append.

Run the tests:
    uv run pytest day1_python_core/solutions/p04_fizz_buzz.py
"""


def fizz_buzz(n: int) -> list[str]:
    result = []
    for i in range(1, n + 1):
        if i % 15 == 0:  # check the strictest case FIRST
            result.append("FizzBuzz")
        elif i % 3 == 0:
            result.append("Fizz")
        elif i % 5 == 0:
            result.append("Buzz")
        else:
            result.append(str(i))
    return result


# --- Tests: don't edit below this line ---------------------------------------


def test_small():
    assert fizz_buzz(1) == ["1"]
    assert fizz_buzz(5) == ["1", "2", "Fizz", "4", "Buzz"]


def test_fifteen():
    assert fizz_buzz(15)[-1] == "FizzBuzz"
    assert fizz_buzz(15).count("Fizz") == 4
    assert fizz_buzz(15).count("Buzz") == 2


def test_length():
    assert len(fizz_buzz(100)) == 100
