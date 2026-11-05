"""Day 1 - Topic 1 - Exercise 3: User input, f-strings, comments and PEP 8.

Run (from the repo root):
uv run day1_python_core/01_basics/ex03_input_fstrings_comments_pep8.py

PART 1 (LEARN)    Read the code and comments, run it, change values, observe.
PART 2 (PRACTICE) Replace every `None` placeholder with your own code.
                  Re-run until every line in the scorecard says PASS.
                  P9 (PEP 8 clean-up) is checked with ruff, not the scorecard.

Set INTERACTIVE = False if you want to run the file without typing input.
"""

# This is a module docstring (above). It describes the whole file and is
# what `help()` and editors show. Docstrings use triple double-quotes.

INTERACTIVE = True  # constant (UPPER_CASE): flip to False to skip input()

# =============================================================================
# PART 1 - LEARN
# =============================================================================
print("=" * 70)
print("PART 1 - LEARN: input, f-strings, comments, PEP 8")
print("=" * 70)

# --- 1.1 input() always returns a string -------------------------------------
print("\n1.1 input()")
if INTERACTIVE:
    name = input("Your first name: ")
    years_text = input("Years of experience: ")
else:
    name, years_text = "Brijesh", "15"

# .strip() removes accidental spaces/newlines around what the user typed.
name = name.strip().title()
years = int(years_text)  # crashes on "abc" - validation comes on Day 2
print("type of years_text:", type(years_text).__name__)  # str
print("type of years     :", type(years).__name__)  # int

# --- 1.2 f-string basics -----------------------------------------------------
print("\n1.2 f-strings")
# Put f before the quotes; anything inside {} is evaluated as Python.
print(f"Hello {name}, {years} years in, {years * 12} months of experience.")
# Older styles you'll see in legacy code - recognise them, don't write them:
print("Hello %s" % name)  # printf-style (oldest)  # noqa: UP031
print("Hello {}".format(name))  # str.format()  # noqa: UP032

# --- 1.3 Number formatting ---------------------------------------------------
# Format spec goes after a colon: {value:spec}
print("\n1.3 Number formatting")
portfolio_value = 12_345_678.9
ytd_return = 0.08734
units = 42

print(f"{portfolio_value:.2f}")  # 12345678.90   - 2 decimals
print(f"{portfolio_value:,.2f}")  # 12,345,678.90 - thousands separator
print(f"{portfolio_value:_.0f}")  # 12_345_679    - underscore separator
print(f"{ytd_return:.2%}")  # 8.73%         - multiply by 100 + %
print(f"{units:05d}")  # 00042         - zero-pad to width 5
print(f"{portfolio_value:.2e}")  # 1.23e+07      - scientific

# --- 1.4 Alignment and width (tables in the terminal) ------------------------
print("\n1.4 Alignment")
# <  left   >  right   ^  centre   ; the number is the width
print(f"{'Ticker':<8}|{'Qty':>6}|{'Price':>10}")
print(f"{'INFY':<8}|{250:>6}|{1842.75:>10.2f}")
print(f"{'TCS':<8}|{40:>6}|{3911.1:>10.2f}")
print(f"{' END ':*^26}")  # fill character * , centred in 26

# --- 1.5 Expressions, debugging and quotes inside f-strings ------------------
print("\n1.5 Expressions and debug")
fee_rate = 0.0025
trade_value = 250 * 1842.75
print(f"Fee: {trade_value * fee_rate:,.2f}")  # any expression works
print(f"{trade_value=}")  # debug form: prints 'trade_value=460687.5'
print(f"{fee_rate=:.2%}")  # debug + format spec
print(f"Name upper: {name.upper()}")  # call methods inside {}

# --- 1.6 Multi-line f-strings ------------------------------------------------
summary = (
    f"Client : {name}\n"
    f"Value  : {portfolio_value:,.2f}\n"  # adjacent strings join automatically
    f"Return : {ytd_return:.1%}"
)
print("\n1.6 Multi-line")
print(summary)

# --- 1.7 Comments: explain WHY, not WHAT -------------------------------------
print("\n1.7 Comments")
# BAD:  x = x * 0.82   # multiply x by 0.82
# GOOD: the comment gives information the code cannot:
haircut = 0.82  # 18% haircut on pledged equity, per risk policy RP-12
collateral_value = 500_000 * haircut
print(f"Collateral value after haircut: {collateral_value:,.0f}")
# Use comments for intent, assumptions, business rules and links to tickets.
# Delete commented-out code; Git keeps history.

# --- 1.8 PEP 8 in practice ---------------------------------------------------
# Compare these two blocks. Both run. Only one is readable at 2 a.m.
#
#   BAD                                   GOOD
#   TotalAmt=qty*Price                    total_amount = qty * price
#   if(TotalAmt>1000):print("big")        if total_amount > 1000:
#                                             print("big")
#   if flag==True: ...                    if flag: ...
#   if value==None: ...                   if value is None: ...
#   import os,sys                         import os
#                                         import sys
#
# Run the linter and formatter from the repo root:
#   uv run ruff check .        -> finds problems
#   uv run ruff format .       -> rewrites spacing, quotes, line breaks
print("\n1.8 PEP 8: see the comments in this section, then run ruff.")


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

client = "Ravi Iyer"
aum = 4_250_000.5  # assets under management
growth = 0.1234
risk_band = 3

# P1. Build "Client: Ravi Iyer" using an f-string.
p1 = None
check("P1", p1, "Client: Ravi Iyer")

# P2. Format aum with thousands separators and 2 decimals, prefixed "INR ".
p2 = None
check("P2", p2, "INR 4,250,000.50")

# P3. Format growth as a percentage with 1 decimal place.
p3 = None
check("P3", p3, "12.3%")

# P4. Zero-pad risk_band to 3 digits and prefix with "RB-".
p4 = None
check("P4", p4, "RB-003")

# P5. Right-align the word "Total" in a field 10 characters wide.
p5 = None
check("P5", p5, "     Total")

# P6. Use the debug form {name=} to produce exactly "risk_band=3".
p6 = None
check("P6", p6, "risk_band=3")

# P7. Centre " REPORT " in a 20-wide field padded with "-".
p7 = None
check("P7", p7, "------ REPORT ------")

# P8. One table row: ticker left-aligned in 6, qty right-aligned in 5,
#     price right-aligned in 9 with 2 decimals, separated by "|".
ticker, qty, px = "HDFC", 75, 1601.4
p8 = None
check("P8", p8, "HDFC  |   75|  1601.40")

# P9. PEP 8 CLEAN-UP (checked with ruff, not the scorecard).
#     The block below runs, but breaks several style rules.
#     1. Run:  uv run ruff check <path to this file>
#     2. Fix every reported issue by hand (don't use --fix yet; learn them).
#     3. Keep the behaviour the same: it should still print
#        "No discount code. Total: 1350.00".
#     4. Run:  uv run ruff format <path to this file>  and see what changes.
#     Done when `ruff check` prints "All checks passed!" and
#     `ruff format --check` says the file is already formatted.
#     Expect ~15 issues: E401, F401, N816, E711, E712, E713, E701.
# ----- messy block starts ----------------------------------------------------
import os, sys
orderTotal=1500
isVip=True
discountCode=None
if isVip==True: orderTotal=orderTotal*0.9
if discountCode==None: print(f"No discount code. Total: {orderTotal:.2f}")
if not "x" in "box": print("never printed")
# ----- messy block ends ------------------------------------------------------

# P10. INTERACTIVE (no auto-check). Using input(), ask for:
#      a product name, a quantity and a unit price. Convert the numbers,
#      then print a receipt line like:
#          Product: Gold ETF | Qty: 10 | Unit: 54.20 | Total: 542.00
#      Remember: input() returns a str.
if INTERACTIVE:
    print("\nP10 - write your receipt code below this print (inside the if).")
    # your code here
