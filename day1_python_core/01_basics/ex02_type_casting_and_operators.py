"""Day 1 - Topic 1 - Exercise 2: Type casting and operators.

Run:
    uv run day1_python_core/01_basics/ex02_type_casting_and_operators.py

PART 1 (LEARN)    Read the code and comments, run it, change values, observe.
PART 2 (PRACTICE) Replace every `None` placeholder with your own code.
                  Re-run until every line in the scorecard says PASS.
"""

from decimal import ROUND_HALF_UP, Decimal

# =============================================================================
# PART 1 - LEARN
# =============================================================================
print("=" * 70)
print("PART 1 - LEARN: type casting and operators")
print("=" * 70)

# --- 1.1 Casting between types -----------------------------------------------
# Data from files, APIs and input() usually arrives as TEXT. Convert it.
qty_text = "120"
price_text = "99.50"

qty = int(qty_text)  # "120"   -> 120
price = float(price_text)  # "99.50" -> 99.5
print("\n1.1 Casting")
print(qty * price)  # 11940.0 - real arithmetic now
print(qty_text * 2)  # "120120" - string repetition, NOT maths!
print(str(qty) + " units")  # int -> str to join with text

# int() on a float TRUNCATES toward zero; it does not round.
print("int(9.99)  =", int(9.99))  # 9
print("int(-9.99) =", int(-9.99))  # -9
# int() on a decimal-looking string fails: int("4.5") -> ValueError.
# Two-step instead:
print('int(float("4.5")) =', int(float("4.5")))  # 4

# --- 1.2 Rounding gotchas ----------------------------------------------------
print("\n1.2 Rounding")
print("round(2.5) =", round(2.5))  # 2  - half-to-even ("banker's rounding")
print("round(3.5) =", round(3.5))  # 4
print("round(2.675, 2) =", round(2.675, 2))  # 2.67 - float can't hold 2.675
# For money, Decimal with an explicit rounding rule:
fee = Decimal("2.675").quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
print("Decimal half-up:", fee)  # 2.68

# --- 1.3 Truthiness and bool() -----------------------------------------------
print("\n1.3 bool() / truthiness")
print(bool(0), bool(0.0), bool(""), bool(None))  # all False
print(bool(1), bool(-5), bool("0"), bool("False"))  # all True (non-empty str)

# --- 1.4 Arithmetic operators ------------------------------------------------
a, b = 17, 5
print("\n1.4 Arithmetic with a=17, b=5")
print("a + b  =", a + b)  # 22
print("a - b  =", a - b)  # 12
print("a * b  =", a * b)  # 85
print("a / b  =", a / b)  # 3.4  - true division ALWAYS returns float
print("a // b =", a // b)  # 3    - floor division
print("a % b  =", a % b)  # 2    - remainder (modulo)
print("a ** 2 =", a**2)  # 289  - power
print("-17 // 5 =", -17 // 5)  # -4 - floors DOWN, not toward zero
print("divmod(a, b) =", divmod(a, b))  # (3, 2) - both at once

# A practical use of // and %: split minutes into hours + minutes.
total_minutes = 375
print(f"{total_minutes} min = {total_minutes // 60}h {total_minutes % 60}m")

# --- 1.5 Comparison operators ------------------------------------------------
print("\n1.5 Comparison")
balance = 25_000
print("balance > 10000 :", balance > 10_000)
print("balance == 25000:", balance == 25_000)
print("balance != 0    :", balance != 0)
# Comparisons can be CHAINED - reads like maths:
print("10k <= balance < 50k:", 10_000 <= balance < 50_000)

# --- 1.6 Logical operators: and, or, not -------------------------------------
print("\n1.6 Logical")
kyc_ok = True
is_blocked = False
print("can trade:", kyc_ok and not is_blocked)
# Short-circuit: `or` returns the first truthy operand (or the last one).
# Common idiom for a default value:
nickname = ""
display_name = nickname or "Guest"
print("display_name:", display_name)

# --- 1.7 Assignment operators ------------------------------------------------
print("\n1.7 Assignment")
cash = 1000
cash += 250  # cash = cash + 250
cash -= 100  # cash = cash - 100
cash *= 2  # cash = cash * 2
print("cash:", cash)  # 2300
# Python has NO ++ or -- operators. Use += 1.

# --- 1.8 Membership and identity ---------------------------------------------
print("\n1.8 Membership / identity")
print("'NSE' in 'NSE:INFY' ->", "NSE" in "NSE:INFY")
print("'x' not in 'abc'    ->", "x" not in "abc")
limit = None
print("limit is None       ->", limit is None)  # use `is` ONLY for None
# `==` compares VALUES; `is` compares IDENTITY (same object in memory).

# --- 1.9 Precedence ----------------------------------------------------------
print("\n1.9 Precedence")
print("2 + 3 * 4   =", 2 + 3 * 4)  # 14 - * before +
print("(2 + 3) * 4 =", (2 + 3) * 4)  # 20
print("-2 ** 2     =", -(2**2))  # -4 - ** binds tighter than unary minus
print("2 ** 3 ** 2 =", 2**3**2)  # 512 - ** is right-associative: 2**(3**2)


# =============================================================================
# PART 2 - PRACTICE
# =============================================================================
# Replace each `None` with your answer. Do NOT edit the check(...) lines.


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

# These values arrived from a CSV file, so they are all strings.
raw_qty = "40"
raw_price = "312.25"
raw_discount_pct = "5"

# P1. Convert raw_qty to an int and raw_price to a float.
qty = None
price = None
check("P1 qty == 40", qty, 40)
check("P1 price == 312.25", price, 312.25)

# P2. Compute gross = qty * price.
gross = None
check("P2 gross == 12490.0", gross, 12490.0)

# P3. Convert raw_discount_pct to an int, then compute
#     net = gross minus that percentage of gross.
net = None
check("P3 net == 11865.5", net, 11865.5)

# P4. A batch job processes 1_000 records per run. How many FULL runs are
#     needed for 23_456 records, and how many records are left over?
#     Use // and %.
full_runs = None
leftover = None
check("P4 full_runs == 23", full_runs, 23)
check("P4 leftover == 456", leftover, 456)

# P5. Convert 9_754 seconds into hours, minutes and seconds
#     (expected 2h 42m 34s). Use // and %.
seconds = 9_754
hours = None
minutes = None
secs = None
check("P5 hours == 2", hours, 2)
check("P5 minutes == 42", minutes, 42)
check("P5 secs == 34", secs, 34)

# P6. A loan is eligible if credit_score is between 700 and 900 inclusive
#     AND the applicant is not on the blacklist. Use a CHAINED comparison.
credit_score = 742
on_blacklist = False
is_eligible = None
check(
    "P6 is_eligible is True",
    None if is_eligible is None else (is_eligible is True),
    True,
)

# P7. Use `or` to give `branch` the default "HEAD-OFFICE" when
#     user_branch is an empty string.
user_branch = ""
branch = None
check("P7 branch == 'HEAD-OFFICE'", branch, "HEAD-OFFICE")

# P8. Start with points = 100. Using only augmented assignment (+=, -=, *=,
#     //=), add 50, subtract 30, multiply by 3, then floor-divide by 4.
points = 100
# your four lines here:

check("P8 points == 90", points if points != 100 else None, 90)

# P9. Is "USDINR" in the list of supported pairs string below? Use `in`.
supported_pairs = "EURUSD,GBPUSD,USDINR,USDJPY"
pair_supported = None
check(
    "P9 pair_supported is True",
    None if pair_supported is None else (pair_supported is True),
    True,
)

# P10. Round the interest amount to 2 decimal places the "money way":
#      Decimal + quantize + ROUND_HALF_UP (both already imported).
raw_interest = "1045.125"
interest = None
check("P10 interest == Decimal('1045.13')", interest, Decimal("1045.13"))

# P11. Without running it first, predict the value of 10 - 4 / 2 ** 2
#      and type your prediction as a float literal. Then run and confirm.
prediction = None
check("P11 prediction == 9.0", prediction, 10 - 4 / 2**2)
