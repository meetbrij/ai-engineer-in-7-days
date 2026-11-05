"""Day 1 - Topic 2 - Exercise 3: Common logic patterns.

Run (from the repo root):
uv run day1_python_core/02_control_flow/ex03_logic_patterns.py

PART 1 (LEARN)    Read the code and comments, run it, change values, observe.
PART 2 (PRACTICE) Replace every `None` placeholder with your own code.
                  Re-run until every line in the scorecard says PASS.

These patterns show up in interviews constantly. Write them by hand here;
in real code, prefer the built-ins mentioned in the comments.
"""

import math

# =============================================================================
# PART 1 - LEARN
# =============================================================================
print("=" * 70)
print("PART 1 - LEARN: logic patterns")
print("=" * 70)

daily_pnl = [1200, -450, 800, -1300, 2200, 150, -90]

# --- 1.1 Accumulator: running total ------------------------------------------
total = 0  # 1. start with the identity value (0 for +)
for pnl in daily_pnl:
    total += pnl  # 2. combine each item into the running value
print("\n1.1 Accumulator")
print("Total PnL:", total, "| built-in:", sum(daily_pnl))

# --- 1.2 Counter -------------------------------------------------------------
loss_days = 0
for pnl in daily_pnl:
    if pnl < 0:
        loss_days += 1
print("\n1.2 Counter")
print("Loss days:", loss_days)

# --- 1.3 Running max / min ---------------------------------------------------
# Start from the FIRST element, not 0 - otherwise an all-negative list breaks.
best = daily_pnl[0]
worst = daily_pnl[0]
for pnl in daily_pnl[1:]:  # [1:] = everything after the first (Topic 3)
    if pnl > best:
        best = pnl
    if pnl < worst:
        worst = pnl
print("\n1.3 Running max/min")
print(f"Best {best}, worst {worst} | built-ins: {max(daily_pnl)}, {min(daily_pnl)}")

# --- 1.4 Factorial: n! = 1 * 2 * ... * n -------------------------------------
n = 6
factorial = 1  # identity value for * is 1, not 0
for k in range(2, n + 1):
    factorial *= k
print("\n1.4 Factorial")
print(f"{n}! = {factorial} | math.factorial: {math.factorial(n)}")

# --- 1.5 Prime check ---------------------------------------------------------
# A number > 1 is prime if no integer from 2 to sqrt(n) divides it.
# Why sqrt? If n = a * b and a > sqrt(n), then b < sqrt(n): we'd have
# already found b.
candidate = 97
is_prime = candidate > 1
for divisor in range(2, math.isqrt(candidate) + 1):  # isqrt = integer sqrt
    if candidate % divisor == 0:
        is_prime = False
        break  # one divisor is enough - stop early
print("\n1.5 Prime check")
print(f"{candidate} is prime? {is_prime}")

# Primes up to 30 with loop-else (else runs when no break happened):
primes = []
for num in range(2, 31):
    for divisor in range(2, math.isqrt(num) + 1):
        if num % divisor == 0:
            break
    else:
        primes.append(num)
print("Primes <= 30:", primes)

# --- 1.6 Fibonacci -----------------------------------------------------------
# Each term is the sum of the previous two: 0, 1, 1, 2, 3, 5, 8, ...
# Keep just the last two values; tuple assignment updates both at once.
a, b = 0, 1
fib_terms = []
for _ in range(10):
    fib_terms.append(a)
    a, b = b, a + b  # right side is evaluated fully BEFORE assigning
print("\n1.6 Fibonacci")
print("First 10:", fib_terms)

# --- 1.7 Digit manipulation with // and % ------------------------------------
number = 40721
digit_sum = 0
reversed_number = 0
temp = number
while temp > 0:
    last_digit = temp % 10  # peel off the last digit
    digit_sum += last_digit
    reversed_number = reversed_number * 10 + last_digit
    temp //= 10  # drop the last digit
print("\n1.7 Digits")
print(f"{number}: digit sum {digit_sum}, reversed {reversed_number}")

# --- 1.8 Search with early exit + any() / all() ------------------------------
print("\n1.8 Search")
limits_breached = False
exposures = [0.4, 0.7, 1.2, 0.3]
for exposure in exposures:
    if exposure > 1.0:
        limits_breached = True
        break
print("Any exposure > 1.0?", limits_breached)
# Built-in equivalents (generator expressions - Topic 3/4):
print("any():", any(e > 1.0 for e in exposures))
print("all() below 2.0:", all(e < 2.0 for e in exposures))

# --- 1.9 Compound growth (simulation with while) -----------------------------
print("\n1.9 SIP simulation")
monthly_sip = 10_000
monthly_rate = 0.12 / 12
corpus = 0.0
months = 0
while corpus < 1_000_000:
    corpus = corpus * (1 + monthly_rate) + monthly_sip
    months += 1
print(f"10L reached in {months} months ({months / 12:.1f} years)")


# =============================================================================
# PART 2 - PRACTICE
# =============================================================================
# Replace each `None` with your answer. Do NOT edit the check(...) lines.
# Don't use sum/max/min/math.factorial etc. - write the loops yourself.


def check(label, actual, expected):
    if actual is None:
        print(f"[TODO] {label}")
    elif actual == expected:
        print(f"[PASS] {label}")
    else:
        print(f"[FAIL] {label} -> expected {expected!r}, got {actual!r}")


print("\n" + "=" * 70)
print("PART 2 - PRACTICE scorecard")
print("=" * 70)

trade_sizes = [120, 45, 300, 15, 980, 60, 300, 5]

# P1. Average trade size (total / count) using a loop for both total and count.
average_size = None
check("P1 average_size", average_size, 228.125)

# P2. Largest trade size AND how many times it appears.
largest = None
largest_count = None
check("P2 largest", largest, 980)
check("P2 largest_count", largest_count, 1)

# P3. Count trades strictly between 50 and 500.
mid_size_count = None
check("P3 mid_size_count", mid_size_count, 4)

# P4. 10! using a while loop (not for).
factorial_10 = None
check("P4 factorial_10", factorial_10, 3_628_800)

# P5. Is 221 prime? Use the sqrt optimisation and break.
p5_number = 221
p5_is_prime = None
check(
    "P5 221 is not prime (13 x 17)",
    None if p5_is_prime is None else (p5_is_prime is False),
    True,
)

# P6. Count the primes below 100.
prime_count_below_100 = None
check("P6 prime_count_below_100", prime_count_below_100, 25)

# P7. The 20th Fibonacci term, counting F(0)=0, F(1)=1 (so F(20)).
fib_20 = None
check("P7 fib_20", fib_20, 6765)

# P8. The first Fibonacci number greater than 1000.
first_fib_over_1000 = None
check("P8 first_fib_over_1000", first_fib_over_1000, 1597)

# P9. Is 12321 a palindrome number? Reverse it with // and % (no strings!).
p9_number = 12321
is_palindrome = None
check(
    "P9 12321 is a palindrome",
    None if is_palindrome is None else (is_palindrome is True),
    True,
)

# P10. FizzBuzz, interview classic. For 1..15 build a list `fizzbuzz` where
#      multiples of 3 -> "Fizz", of 5 -> "Buzz", of both -> "FizzBuzz",
#      otherwise the number as a string. Use fizzbuzz.append(value).
#      Careful with branch ORDER.
fizzbuzz = None
check(
    "P10 fizzbuzz",
    fizzbuzz,
    [
        "1",
        "2",
        "Fizz",
        "4",
        "Buzz",
        "Fizz",
        "7",
        "8",
        "Fizz",
        "Buzz",
        "11",
        "Fizz",
        "13",
        "14",
        "FizzBuzz",
    ],
)

# P11. Max drawdown (risk interview favourite). Walk through `equity` and
#      track the running peak; drawdown at each point = peak - value.
#      Store the LARGEST drawdown seen.
equity = [100, 120, 110, 130, 90, 95, 140, 125]
max_drawdown = None
check("P11 max_drawdown", max_drawdown, 40)
