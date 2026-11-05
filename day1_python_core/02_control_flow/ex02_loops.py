"""Day 1 - Topic 2 - Exercise 2: Loops.

Run (from the repo root):
uv run day1_python_core/02_control_flow/ex02_loops.py

PART 1 (LEARN)    Read the code and comments, run it, change values, observe.
PART 2 (PRACTICE) Replace every `None` placeholder with your own code.
                  Re-run until every line in the scorecard says PASS.

Note: a few examples use simple lists like ["INFY", "TCS"]. A list is an
ordered collection in square brackets - covered fully in Topic 3.
"""

# =============================================================================
# PART 1 - LEARN
# =============================================================================
print("=" * 70)
print("PART 1 - LEARN: loops")
print("=" * 70)

# --- 1.1 for loops over a sequence -------------------------------------------
print("\n1.1 for over a list and a string")
tickers = ["INFY", "TCS", "HDFC"]
for ticker in tickers:  # `ticker` takes each value in turn
    print("ticker:", ticker)

for ch in "NSE":  # strings are sequences of characters
    print("char:", ch)

# --- 1.2 range() -------------------------------------------------------------
# range(stop), range(start, stop), range(start, stop, step). stop is EXCLUSIVE.
print("\n1.2 range()")
print("range(5)          ->", list(range(5)))  # 0..4
print("range(1, 6)       ->", list(range(1, 6)))  # 1..5
print("range(0, 20, 5)   ->", list(range(0, 20, 5)))  # 0,5,10,15
print("range(10, 0, -3)  ->", list(range(10, 0, -3)))  # 10,7,4,1

for month in range(1, 4):
    print(f"Processing month {month:02d}")

# --- 1.3 enumerate(): index AND value ----------------------------------------
print("\n1.3 enumerate()")
# Non-Pythonic:  for i in range(len(tickers)): print(i, tickers[i])
for position, ticker in enumerate(tickers, start=1):
    print(f"{position}. {ticker}")

# --- 1.4 zip(): walk sequences side by side ----------------------------------
print("\n1.4 zip()")
prices = [1842.75, 3911.10, 1601.40]
quantities = [250, 40, 75]
for ticker, price, qty in zip(tickers, prices, quantities, strict=True):
    # strict=True raises an error if the lists have different lengths -
    # catches data bugs early instead of silently dropping rows.
    print(f"{ticker:<5} {qty:>4} x {price:>9,.2f} = {qty * price:>12,.2f}")

# --- 1.5 while loops ---------------------------------------------------------
# Use when you don't know in advance how many iterations are needed.
print("\n1.5 while: years for a deposit to double at 7%")
principal = 100_000.0
target = 200_000.0
years = 0
while principal < target:  # checked BEFORE every iteration
    principal *= 1.07
    years += 1  # moves us toward ending the loop
print(f"Doubled in {years} years -> {principal:,.2f}")

# --- 1.6 break and continue --------------------------------------------------
print("\n1.6 break / continue")
transactions = [500, -200, 0, 1200, -50_000, 300]
for amount in transactions:
    if amount == 0:
        continue  # skip zero rows, go to next item
    if amount < -10_000:
        print(f"Suspicious debit {amount}: stop and escalate")
        break  # leave the loop entirely
    print("processed", amount)

# --- 1.7 pass: a do-nothing placeholder --------------------------------------
# `_` is the convention for "I don't need this loop variable".
for _ in tickers:
    pass  # placeholder; a loop body is required by syntax

# --- 1.8 Loop else: runs only if the loop did NOT break ----------------------
print("\n1.8 loop-else")
watchlist = ["WIPRO", "INFY", "ITC"]
search_for = "TCS"
for ticker in watchlist:
    if ticker == search_for:
        print(f"{search_for} found")
        break
else:
    print(f"{search_for} not in watchlist")  # no break happened

# --- 1.9 Retry pattern with while + break (you'll use this for API calls) ----
print("\n1.9 Retry pattern")
max_attempts = 3
attempt = 0
simulated_results = ["timeout", "timeout", "ok"]
while attempt < max_attempts:
    result = simulated_results[attempt]
    attempt += 1
    print(f"attempt {attempt}: {result}")
    if result == "ok":
        break
else:
    print("all attempts failed")

# --- 1.10 Nested loops -------------------------------------------------------
# Inner loop runs completely for EACH outer iteration: 3 x 4 = 12 prints.
print("\n1.10 Nested loops: multiplication grid")
for row in range(1, 4):
    line = ""
    for col in range(1, 5):
        line += f"{row * col:4d}"
    print(line)


# =============================================================================
# PART 2 - PRACTICE
# =============================================================================
# Replace each `None` with your answer. Do NOT edit the check(...) lines.
# Don't use sum(), max(), min() or similar built-ins here - write the loops.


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

# P1. Using a for loop and range(), add up all multiples of 5 from 5 to 100
#     inclusive. Hint: use the step argument.
total_multiples_of_5 = None
check("P1 sum of multiples of 5 up to 100", total_multiples_of_5, 1050)

# P2. Build a string of the even numbers from 2 to 12 separated by "-"
#     ("2-4-6-8-10-12"). Use a loop. Watch for a trailing "-".
evens_text = None
check("P2 evens_text", evens_text, "2-4-6-8-10-12")

# P3. Using enumerate(start=1), find the POSITION of "ITC" in `stocks`.
stocks = ["WIPRO", "INFY", "ITC", "TCS"]
itc_position = None
check("P3 ITC position (1-based)", itc_position, 3)

# P4. Using zip(), compute the total portfolio value: sum of qty * price.
p4_qty = [10, 25, 5]
p4_price = [1500.0, 220.0, 3200.0]
portfolio_value = None
check("P4 portfolio_value", portfolio_value, 36500.0)

# P5. EMI-style countdown with while: a loan balance of 100_000 is reduced
#     by a payment of 12_000 each month until it is paid off (<= 0).
#     How many payments are needed?
loan_balance = 100_000
monthly_payment = 12_000
payments_needed = None
check("P5 payments_needed", payments_needed, 9)

# P6. Loop through `readings`. Skip None values with `continue`. Stop with
#     `break` at the first negative value. Add up everything processed
#     before the break.
readings = [10, None, 20, 30, None, -1, 40]
processed_total = None
check("P6 processed_total", processed_total, 60)

# P7. Use a for loop with an else clause: set `has_bad_account` to True if
#     any account number in `accounts` does NOT start with "AC", otherwise
#     False. Hint: str.startswith("AC").
accounts = ["AC1001", "AC1002", "XX1003", "AC1004"]
has_bad_account = None
# your for/else here:

check(
    "P7 has_bad_account is True",
    None if has_bad_account is None else (has_bad_account is True),
    True,
)

# P8. Retry simulation: try up to `max_tries` times. Each try reads the next
#     value from `responses`. Stop at the first 200. Record how many tries
#     were used in `tries_used`, and set `succeeded` True/False.
responses = [503, 503, 503, 200]
max_tries = 3
tries_used = None
succeeded = None
check("P8 tries_used", tries_used, 3)
check(
    "P8 succeeded is False",
    None if succeeded is None else (succeeded is False),
    True,
)

# P9. Nested loops: count how many (i, j) pairs with i and j each in 1..6
#     (two dice) add up to 7.
pairs_summing_to_7 = None
check("P9 dice pairs summing to 7", pairs_summing_to_7, 6)

# P10. Build a right-angled triangle of "*" with 4 rows using nested loops
#      (or one loop and string repetition). Rows are separated by "\n".
#      Expected:
#      *
#      **
#      ***
#      ****
triangle = None
check("P10 triangle", triangle, "*\n**\n***\n****")
