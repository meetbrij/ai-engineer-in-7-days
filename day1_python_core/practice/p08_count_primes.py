"""P08 - Count Primes  [Medium]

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
    uv run pytest day1_python_core/practice/p08_count_primes.py
"""

import math


def check_if_prime(n):
    if n <= 1:
        return False
    if n == 2:
        return True
    if n % 2 == 0:
        return False

    # math.isqrt(n) returns a perfect integer directly!
    limit = math.isqrt(n) + 1
    print(f"sqrt of {n} is {math.isqrt(n)} and limit {limit}")

    for i in range(3, limit, 2):
        print(f"n,i is {n, i} and n mod i is {n % i}")
        if n % i == 0:
            print("returning false")
            return False
    print("returning true")
    return True


# check_if_prime(9)
# check_if_prime(87)
# check_if_prime(89)


def count_primes(n: int) -> int:
    # Sieve of Eratosthenes: O(n log log n).
    if n < 3:
        return 0
    is_prime = [True] * n
    is_prime[0] = is_prime[1] = False
    print(f"is_prime all true: {is_prime}")
    for p in range(2, math.isqrt(n) + 1):
        if is_prime[p]:
            print(f"p is: {p} and p x p is {p * p}")
            for multiple in range(p * p, n, p):  # smaller multiples already done
                print(f"mutliple is {multiple}")
                is_prime[multiple] = False
            print(f"is_prime: {is_prime}")
    # print(f"is_prime: {is_prime}")
    print(f"prime nums are: {[num for num, prime in enumerate(is_prime) if prime]}")
    return sum(is_prime)  # True counts as 1


print(f"sum is {count_primes(29)}")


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
