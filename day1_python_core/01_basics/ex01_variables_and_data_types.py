"""Day 1 - Topic 1 - Exercise 1: Variables and data types.

Run:
    uv run day1_python_core/01_basics/ex01_variables_and_data_types.py

PART 1 (LEARN)    Read the code and comments, run it, change values, observe.
PART 2 (PRACTICE) Replace every `None` placeholder with your own code.
                  Re-run until every line in the scorecard says PASS.
"""

# =============================================================================
# PART 1 - LEARN
# =============================================================================
print("=" * 70)
print("PART 1 - LEARN: variables and data types")
print("=" * 70)

# --- 1.1 Creating variables --------------------------------------------------
# A variable is a NAME that points at a VALUE. No type declaration needed.
client_name = "Asha Mehta"  # str  - text
units_held = 250  # int  - whole number
unit_price = 1842.75  # float - number with a decimal point
is_premium = True  # bool - True or False (capital T / F)
relationship_manager = None  # None - "no value yet"

print("\n1.1 Creating variables")
print(client_name, units_held, unit_price, is_premium, relationship_manager)

# --- 1.2 Checking types with type() ------------------------------------------
# Every VALUE has a type. type() tells you what it is.
print("\n1.2 type() of each value")
print(type(client_name))  # <class 'str'>
print(type(units_held))  # <class 'int'>
print(type(unit_price))  # <class 'float'>
print(type(is_premium))  # <class 'bool'>
print(type(relationship_manager))  # <class 'NoneType'>

# isinstance() is the preferred way to CHECK a type in real code.
print("units_held is an int?", isinstance(units_held, int))

# --- 1.3 Dynamic typing ------------------------------------------------------
# The same name can be re-pointed at a value of a different type.
# Legal, but confusing - avoid doing this in real code.
order_id = 1001
print("\n1.3 Dynamic typing")
print(order_id, type(order_id))
order_id = "ORD-1001"
print(order_id, type(order_id))

# --- 1.4 Naming rules and conventions (PEP 8) --------------------------------
# snake_case for variables, UPPER_CASE for constants.
MAX_DAILY_TRADES = 50  # constant by convention - don't reassign
trade_count_today = 12  # good: descriptive snake_case
# tradeCountToday = 12   # works, but camelCase is not Python style
# 2nd_trade = 5          # SyntaxError: cannot start with a digit
# list = [1, 2]          # works, but SHADOWS the built-in list() - avoid

print("\n1.4 Naming")
print("Trades left today:", MAX_DAILY_TRADES - trade_count_today)

# --- 1.5 Numbers: int and float ----------------------------------------------
population = 1_428_627_663  # underscores make big numbers readable
big = 2**100  # Python ints have no size limit
print("\n1.5 Numbers")
print("Population:", population)
print("2**100 =", big)

# Floats are binary approximations. This surprises everyone once:
print("0.1 + 0.2 =", 0.1 + 0.2)  # 0.30000000000000004
print("0.1 + 0.2 == 0.3 ?", 0.1 + 0.2 == 0.3)  # False!
# For money, use Decimal (from the standard library). Pass STRINGS to it.
from decimal import Decimal

print("Decimal:", Decimal("0.1") + Decimal("0.2"))  # 0.3 exactly

# --- 1.6 Strings -------------------------------------------------------------
# Single or double quotes are equivalent; pick one and be consistent.
# Triple quotes allow multi-line text.
ticker = "INFY"
note = 'She said "buy"'  # use the other quote type to embed quotes
disclaimer = """Past performance is not
indicative of future results."""
print("\n1.6 Strings")
print(ticker, "|", note)
print(disclaimer)
print("Length of disclaimer:", len(disclaimer))

# --- 1.7 Booleans and None ---------------------------------------------------
# bool is actually a subclass of int: True == 1, False == 0.
print("\n1.7 Booleans and None")
print("True + True =", True + True)  # 2 (works, but don't rely on it)
# Always compare with None using `is`, never `==`.
print("RM assigned?", relationship_manager is not None)

# --- 1.8 Multiple assignment and swapping ------------------------------------
bid, ask = 1842.50, 1843.00  # assign two names at once
print("\n1.8 Multiple assignment")
print("bid:", bid, "ask:", ask)
bid, ask = ask, bid  # swap in one line - no temp variable needed
print("after swap -> bid:", bid, "ask:", ask)

# --- 1.9 Variables are references --------------------------------------------
# id() returns an object's identity. Two names can point to the same object.
a = 500
b = a
print("\n1.9 References")
print("a is b ?", a is b)  # True - same object
b = b + 1  # ints are immutable: this creates a NEW object for b
print("a =", a, "b =", b)  # a is unchanged


# =============================================================================
# PART 2 - PRACTICE
# =============================================================================
# Replace each `None` with your answer. Do NOT edit the check(...) lines.
# check(label, your_value, expected) prints PASS, FAIL or TODO.
# (It's a function - you'll learn to write these in Topic 4.)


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

# P1. Create a variable `account_number` holding the TEXT "SG-40021".
account_number = None
check("P1 account_number is the str 'SG-40021'", account_number, "SG-40021")

# P2. Create `monthly_sip` holding the whole number 15000 written with an
#     underscore as a thousands separator.
monthly_sip = None
check("P2 monthly_sip == 15000", monthly_sip, 15000)
check(
    "P2 monthly_sip is an int",
    None if monthly_sip is None else type(monthly_sip).__name__,
    "int",
)

# P3. Create `nav` (net asset value) holding 87.43.
nav = None
check("P3 nav == 87.43", nav, 87.43)

# P4. Create `kyc_complete` holding the boolean for "yes".
kyc_complete = None
check(
    "P4 kyc_complete is the bool True",
    None if kyc_complete is None else (kyc_complete is True),
    True,
)

# P5. Using type() and .__name__, store the type NAME of `nav` as a string,
#     e.g. type(x).__name__ gives 'int' for an int.
nav_type_name = None
check("P5 nav_type_name == 'float'", nav_type_name, "float")

# P6. Swap the two values below in ONE line (no temp variable).
#     After your line, `fx_from` should be "INR" and `fx_to` should be "USD".
fx_from, fx_to = "USD", "INR"
# your swap line here:

check("P6 fx_from swapped", fx_from if fx_from != "USD" else None, "INR")
check("P6 fx_to swapped", fx_to if fx_to != "INR" else None, "USD")

# P7. Using Decimal (already imported above), compute the EXACT total of
#     the three fees "0.10", "0.20" and "0.05". Remember: pass strings.
total_fees = None
check("P7 total_fees == Decimal('0.35')", total_fees, Decimal("0.35"))

# P8. Store in `float_surprise` the result of the expression
#     0.1 + 0.2 == 0.3  (just write the expression, don't type the answer).
float_surprise = None
check(
    "P8 float_surprise is the bool False",
    None if float_surprise is None else (float_surprise is False),
    True,
)

# P9. A client has no nominee yet. Create `nominee` meaning "no value",
#     then create `has_nominee` by testing nominee against None with `is`.
#     (We check has_nominee, so `nominee` itself must be None here.)
nominee = None
has_nominee = None
check(
    "P9 has_nominee is False",
    None if has_nominee is None else (has_nominee is False),
    True,
)

# P10. Store the number of characters in the string below in `msg_length`
#      using len().
alert_message = "Margin call: top up by EOD"
msg_length = None
check("P10 msg_length == 26", msg_length, 26)
