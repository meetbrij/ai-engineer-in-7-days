"""Day 1 - Topic 2 - Exercise 1: Conditionals.

Run (from the repo root):
uv run day1_python_core/02_control_flow/ex01_conditionals.py

PART 1 (LEARN)    Read the code and comments, run it, change values, observe.
PART 2 (PRACTICE) Replace every `None` placeholder with your own code.
                  Re-run until every line in the scorecard says PASS.
"""

# =============================================================================
# PART 1 - LEARN
# =============================================================================
print("=" * 70)
print("PART 1 - LEARN: conditionals")
print("=" * 70)

# --- 1.1 if / elif / else ----------------------------------------------------
# Tested top to bottom. The FIRST true branch runs; the rest are skipped.
credit_score = 712

if credit_score >= 750:
    band = "A"
elif credit_score >= 650:  # only reached if score < 750
    band = "B"
elif credit_score >= 550:
    band = "C"
else:  # nothing above matched
    band = "D"
print("\n1.1 if/elif/else")
print(f"Score {credit_score} -> band {band}")

# Why order matters: if we tested `>= 550` first, 712 would wrongly be "C".

# --- 1.2 Truthiness in conditions --------------------------------------------
print("\n1.2 Truthiness")
remarks = ""
if remarks:  # empty string is falsy
    print("Remarks:", remarks)
else:
    print("No remarks entered")

nominee = None
if nominee is None:  # the right way to test for None
    print("Nominee not set")

# --- 1.3 Combining conditions with and / or / not ----------------------------
print("\n1.3 Combining conditions")
age = 34
annual_income = 1_800_000
has_default = False

if age >= 21 and annual_income >= 1_200_000 and not has_default:
    print("Eligible for premium card")

# Parentheses make mixed and/or readable (and/or have different precedence).
is_weekend = True
is_holiday = False
market_open = not (is_weekend or is_holiday)
print("Market open?", market_open)

# --- 1.4 Nested conditions vs a flat chain -----------------------------------
print("\n1.4 Nested vs flat")
kyc_ok = True
blocked = False
amount = 75_000
limit = 50_000

# Nested version - works, but the "happy path" drifts to the right:
if kyc_ok:
    if not blocked:
        if amount <= limit:
            nested_status = "approved"
        else:
            nested_status = "over limit"
    else:
        nested_status = "blocked"
else:
    nested_status = "KYC pending"

# Flat version - reject cases first, happy path last. Easier to read & extend.
if not kyc_ok:
    flat_status = "KYC pending"
elif blocked:
    flat_status = "blocked"
elif amount > limit:
    flat_status = "over limit"
else:
    flat_status = "approved"

print("nested:", nested_status, "| flat:", flat_status)

# --- 1.5 Conditional expression (ternary) ------------------------------------
print("\n1.5 Conditional expression")
is_premium = False
fee = 0 if is_premium else 250  # value_if_true if condition else value_if_false
print("Fee:", fee)
label = "profit" if (pnl := 1250.0) > 0 else "loss"  # := assigns AND returns
print(f"PnL {pnl} is a {label}")

# --- 1.6 match / case --------------------------------------------------------
print("\n1.6 match/case")
order_type = "STOP_LIMIT"

match order_type:
    case "MARKET":
        description = "Execute now at best price"
    case "LIMIT" | "STOP_LIMIT":  # | means "either of these"
        description = "Execute only at the given price or better"
    case "STOP":
        description = "Becomes a market order when triggered"
    case _:  # _ is the wildcard: matches anything else
        description = "Unknown order type"
print(f"{order_type}: {description}")

# match can also use guards (if ...) and capture values:
quantity = 0
match quantity:
    case 0:
        qty_msg = "nothing to do"
    case n if n < 0:
        qty_msg = f"sell {-n} units"
    case n:
        qty_msg = f"buy {n} units"
print("quantity", quantity, "->", qty_msg)

# match can destructure tuples - a preview of pattern matching on data:
event = ("TRADE", "INFY", 100)
match event:
    case ("TRADE", ticker, qty):
        print(f"Trade event: {qty} x {ticker}")
    case ("CANCEL", order_id):
        print(f"Cancel {order_id}")
    case _:
        print("Unhandled event")


# =============================================================================
# PART 2 - PRACTICE
# =============================================================================
# Replace each `None` with your answer. Do NOT edit the check(...) lines.
# Tip: once a task passes, change the input values and re-run to make sure
# every branch of your logic works - not just the one being checked.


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

# P1. Income-tax style slab. Set `slab` using if/elif/else:
#     income <= 300_000           -> "NIL"
#     300_001 to 700_000          -> "5%"
#     700_001 to 1_000_000        -> "10%"
#     above 1_000_000             -> "30%"
income = 850_000
slab = None
# your if/elif/else here:

check("P1 slab for 850,000", slab, "10%")

# P2. Set `parity` to "even" or "odd" for `n` using a CONDITIONAL EXPRESSION
#     (one line, no if-block). Hint: n % 2.
n = 47
parity = None
check("P2 parity of 47", parity, "odd")

# P3. Leap year rule: divisible by 4, EXCEPT centuries, which must be
#     divisible by 400. Set `is_leap` (True/False) with ONE boolean expression.
#     (2000 -> True, 1900 -> False, 2024 -> True, 2023 -> False)
year = 1900
is_leap = None
check(
    "P3 1900 is not a leap year",
    None if is_leap is None else (is_leap is False),
    True,
)

# P4. Withdrawal decision. Set `decision` using a FLAT if/elif chain
#     (reject cases first):
#       card_blocked            -> "BLOCKED"
#       amount > balance        -> "INSUFFICIENT_FUNDS"
#       amount > daily_limit    -> "LIMIT_EXCEEDED"
#       otherwise               -> "DISPENSE"
card_blocked = False
balance = 40_000
daily_limit = 25_000
withdraw_amount = 30_000
decision = None
# your if/elif chain here:

check("P4 decision", decision, "LIMIT_EXCEEDED")

# P5. Use match/case on `status_code` to set `meaning`:
#     200 -> "OK", 201 -> "Created", 400 or 422 -> "Bad request",
#     401 or 403 -> "Auth problem", 404 -> "Not found",
#     anything else -> "Other"
#     (You'll use exactly this when calling APIs on Day 3.)
status_code = 403
meaning = None
# your match here:

check("P5 meaning of 403", meaning, "Auth problem")

# P6. Use match/case with a GUARD to set `size_bucket` from `order_value`:
#     less than 0          -> "invalid"
#     less than 100_000    -> "retail"
#     less than 10_000_000 -> "HNI"
#     otherwise            -> "institutional"
order_value = 2_500_000
size_bucket = None
# your match here:

check("P6 bucket for 2,500,000", size_bucket, "HNI")

# P7. Use match/case to DESTRUCTURE `command` (a tuple) and set `reply`:
#     ("BUY", ticker, qty)  -> f"Buying {qty} {ticker}"
#     ("SELL", ticker, qty) -> f"Selling {qty} {ticker}"
#     ("QUOTE", ticker)     -> f"Quote for {ticker}"
#     anything else         -> "Unknown command"
command = ("SELL", "TCS", 15)
reply = None
# your match here:

check("P7 reply", reply, "Selling 15 TCS")

# P8. Rewrite this nested block as a flat chain that gives the same result,
#     storing the result in `flat_result`. Then try changing the three
#     inputs and confirm both versions always agree.
is_member = True
cart_total = 1_800
has_coupon = False

if is_member:
    if cart_total >= 2_000:
        nested_result = "free shipping"
    else:
        if has_coupon:
            nested_result = "free shipping"
        else:
            nested_result = "member rate"
else:
    nested_result = "standard rate"

flat_result = None
# your flat if/elif/else here:

check("P8 flat == nested", flat_result, nested_result)
