"""P07 - Fibonacci Number  [Easy]  - SOLUTION

Based on LeetCode 509: https://leetcode.com/problems/fibonacci-number/

F(0) = 0, F(1) = 1, F(n) = F(n - 1) + F(n - 2). Return F(n).

Use a loop that keeps only the last two values. A naive recursive version
works for small n, but the last test (n = 90) would take ages with it.

Examples:
    fib(2) -> 1
    fib(10) -> 55

Concepts: for + range, tuple assignment (a, b = b, a + b).

Run the tests:
    uv run pytest day1_python_core/solutions/p07_fibonacci.py
"""


def fib(n: int) -> int:
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b  # the right side is evaluated before assigning
    return a


# --- Tests: don't edit below this line ---------------------------------------


def test_base_cases():
    assert fib(0) == 0
    assert fib(1) == 1


def test_small():
    assert [fib(i) for i in range(10)] == [0, 1, 1, 2, 3, 5, 8, 13, 21, 34]


def test_large_needs_a_loop_not_naive_recursion():
    assert fib(90) == 2880067194370816120
