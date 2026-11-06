"""P08 - Count Primes  [Medium]  - SOLUTION

Based on LeetCode 204: https://leetcode.com/problems/count-primes/

Return how many prime numbers are strictly less than n.

Step 1: make it work by checking each number with trial division up to √n
        (math.isqrt). That passes every test except the last one.
Step 2 (stretch): make the last test fast with the Sieve of Eratosthenes:
        start with a list of True flags, then for each prime p mark
        p*p, p*p+p, ... as not prime.

Examples:
    count_primes(10) -> 4      (2, 3, 5, 7)
    count_primes(0)  -> 0

Concepts: nested loops, break, loop-else or a flag, list of booleans.

Run the tests:
    uv run pytest day1_python_core/solutions/p08_count_primes.py
"""

import math


def count_primes(n: int) -> int:
    # Sieve of Eratosthenes: O(n log log n).
    if n < 3:
        return 0
    is_prime = [True] * n
    is_prime[0] = is_prime[1] = False
    for p in range(2, math.isqrt(n - 1) + 1):
        if is_prime[p]:
            for multiple in range(p * p, n, p):  # smaller multiples already done
                is_prime[multiple] = False
    return sum(is_prime)  # True counts as 1


# --- Tests: don't edit below this line ---------------------------------------


def test_small():
    assert count_primes(0) == 0
    assert count_primes(1) == 0
    assert count_primes(2) == 0  # strictly less than 2
    assert count_primes(3) == 1
    assert count_primes(10) == 4


def test_hundred():
    assert count_primes(100) == 25


def test_stretch_one_million_needs_a_sieve():
    assert count_primes(1_000_000) == 78_498
