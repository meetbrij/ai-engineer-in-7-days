"""Day 1 - Topic 3 - Exercise 3: Sets and dictionaries.

Run (from the repo root):
uv run day1_python_core/03_data_structures/ex03_sets_and_dicts.py

PART 1 (LEARN)    Read the code and comments, run it, change values, observe.
PART 2 (PRACTICE) Replace every `None` placeholder with your own code.
                  Re-run until every line in the scorecard says PASS.
"""

# =============================================================================
# PART 1 - LEARN
# =============================================================================
print("=" * 70)
print("PART 1 - LEARN: sets and dicts")
print("=" * 70)

# --- 1.1 Sets: unique, unordered, fast membership ----------------------------
print("\n1.1 Sets")
sectors = {"IT", "BANKING", "FMCG", "IT"}  # noqa: B033 - dup "IT" is dropped
print(sectors, "| len:", len(sectors))  # order is NOT guaranteed
empty_set = set()  # NOT {} - that's an empty dict
print(type(empty_set).__name__, type({}).__name__)

# Dedupe a list in one step (loses order):
tickers = ["INFY", "TCS", "INFY", "HDFC", "TCS"]
print("unique:", set(tickers))
# Dedupe and KEEP first-seen order (dict keys are ordered and unique):
print("ordered unique:", list(dict.fromkeys(tickers)))

# --- 1.2 Modifying sets ------------------------------------------------------
sectors.add("PHARMA")
sectors.discard("FMCG")  # no error if missing
# sectors.remove("AUTO")  # KeyError if missing
print("after add/discard:", sorted(sectors))  # sorted() for stable display

# --- 1.3 Set algebra ---------------------------------------------------------
print("\n1.3 Set algebra")
fund_a = {"INFY", "TCS", "HDFC", "ITC"}
fund_b = {"TCS", "ITC", "WIPRO", "LT"}
print("in both (&)       :", sorted(fund_a & fund_b))  # intersection
print("in either (|)     :", sorted(fund_a | fund_b))  # union
print("only in A (-)     :", sorted(fund_a - fund_b))  # difference
print("in exactly one (^):", sorted(fund_a ^ fund_b))  # symmetric difference
print("{'TCS'} <= fund_a :", {"TCS"} <= fund_a)  # subset
print("disjoint?         :", fund_a.isdisjoint({"MARUTI"}))

# Membership: `x in set` is O(1) - constant time no matter the size.
# `x in list` is O(n) - it scans. For 1M items that's a big difference.
blocked_accounts = {"AC9001", "AC9002", "AC9003"}
print("AC9002 blocked?", "AC9002" in blocked_accounts)

# --- 1.4 Dicts: key -> value lookup ------------------------------------------
print("\n1.4 Dicts")
client = {
    "id": "C001",
    "name": "Asha Mehta",
    "risk_profile": "moderate",
    "aum": 4_250_000,
}
print(client["name"])  # KeyError if the key doesn't exist
print(client.get("rm"))  # None instead of an error
print(client.get("rm", "unassigned"))  # with a default

# --- 1.5 Add, update, delete -------------------------------------------------
client["rm"] = "Ravi"  # add a new key
client["aum"] += 250_000  # update an existing value
client.update({"city": "Mumbai", "risk_profile": "aggressive"})  # merge many
removed = client.pop("city")  # remove and return value
print("after changes:", client, "| popped:", removed)
merged = client | {"tier": "gold"}  # | creates a NEW merged dict (3.9+)
print("merged tier:", merged["tier"], "| original has tier?", "tier" in client)

# --- 1.6 Iterating -----------------------------------------------------------
print("\n1.6 Iterating")
for key in client:  # iterates KEYS by default
    print("key:", key)
for key, value in client.items():  # key-value pairs - most common
    print(f"{key:>13}: {value}")
print("keys  :", list(client.keys()))
print("values:", list(client.values()))
print("'aum' in client:", "aum" in client)  # `in` checks KEYS

# --- 1.7 Counting pattern ----------------------------------------------------
print("\n1.7 Counting")
sides = ["BUY", "SELL", "BUY", "BUY", "HOLD", "SELL"]
counts = {}
for side in sides:
    counts[side] = counts.get(side, 0) + 1  # default 0 on first sight
print(counts)
# Shortcut you'll use later: collections.Counter(sides)

# --- 1.8 Grouping pattern ----------------------------------------------------
print("\n1.8 Grouping")
trades = [("IT", "INFY"), ("BANK", "HDFC"), ("IT", "TCS"), ("BANK", "ICICI")]
by_sector = {}
for sector, ticker in trades:
    by_sector.setdefault(sector, []).append(ticker)  # create list on first sight
print(by_sector)
# Shortcut you'll use later: collections.defaultdict(list)

# --- 1.9 Inverting and lookup tables -----------------------------------------
print("\n1.9 Lookup tables")
ticker_to_name = {"INFY": "Infosys", "TCS": "Tata Consultancy"}
name_to_ticker = {}
for t, name in ticker_to_name.items():
    name_to_ticker[name] = t
print(name_to_ticker)

# A dict as a dispatch table replaces long if/elif chains:
fee_by_tier = {"silver": 0.005, "gold": 0.003, "platinum": 0.001}
tier = "gold"
print(f"{tier} fee rate: {fee_by_tier.get(tier, 0.01):.1%}")

# --- 1.10 Keys must be hashable (immutable) ----------------------------------
# OK keys: str, int, float, tuple of immutables. NOT OK: list, dict, set.
positions = {("INFY", "NSE"): 250, ("INFY", "BSE"): 50}
print("\n1.10 Tuple keys:", positions[("INFY", "NSE")])
# {["INFY", "NSE"]: 250}  -> TypeError: unhashable type: 'list'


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

monday_logins = {"u1", "u2", "u3", "u5", "u8"}
tuesday_logins = {"u2", "u3", "u4", "u8", "u9"}

# P1. Users who logged in on BOTH days, and users on EITHER day.
both_days = None
either_day = None
check("P1 both_days", both_days, {"u2", "u3", "u8"})
check("P1 either_day", either_day, {"u1", "u2", "u3", "u4", "u5", "u8", "u9"})

# P2. Users who logged in Monday but NOT Tuesday (churn candidates).
monday_only = None
check("P2 monday_only", monday_only, {"u1", "u5"})

# P3. Reconciliation: IDs in the bank statement vs our ledger.
#     missing_in_ledger = in bank, not in ledger
#     missing_in_bank   = in ledger, not in bank
bank_ids = {"T1", "T2", "T3", "T4", "T6"}
ledger_ids = {"T1", "T2", "T4", "T5"}
missing_in_ledger = None
missing_in_bank = None
check("P3 missing_in_ledger", missing_in_ledger, {"T3", "T6"})
check("P3 missing_in_bank", missing_in_bank, {"T5"})

# P4. Build a dict `holding` with keys "ticker" -> "TCS", "qty" -> 40,
#     "avg_price" -> 3650.0. Then add "sector" -> "IT" and increase qty by 10.
holding = None
# your code here:

check(
    "P4 holding",
    holding,
    {"ticker": "TCS", "qty": 50, "avg_price": 3650.0, "sector": "IT"},
)

# P5. Safely read "stop_loss" from `holding` with a default of 0.0.
#     (Don't add it to the dict.)
stop_loss = None
check("P5 stop_loss", stop_loss, 0.0)

# P6. Count the word frequencies in `feedback` (lower-case everything first).
#     Use a dict and .get().
feedback = "Good app good support slow login good UI slow"
word_counts = None
check(
    "P6 word_counts",
    word_counts,
    {"good": 3, "app": 1, "support": 1, "slow": 2, "login": 1, "ui": 1},
)

# P7. From word_counts, find the most common word with a loop over .items().
most_common_word = None
check("P7 most_common_word", most_common_word, "good")

# P8. Group transaction amounts by category: category -> list of amounts.
txns = [
    ("food", 450),
    ("travel", 3200),
    ("food", 120),
    ("utilities", 1800),
    ("travel", 900),
]
by_category = None
check(
    "P8 by_category",
    by_category,
    {"food": [450, 120], "travel": [3200, 900], "utilities": [1800]},
)

# P9. Total spend per category (category -> sum), using by_category from P8.
category_totals = None
check(
    "P9 category_totals",
    category_totals,
    {"food": 570, "travel": 4100, "utilities": 1800},
)

# P10. Use a dict as a dispatch/lookup table instead of if/elif:
#      map each rating to a risk weight; unknown ratings get 1.5.
#      AAA -> 0.2, AA -> 0.3, A -> 0.5, BBB -> 1.0
#      Then compute the weights for `portfolio_ratings` into a list.
portfolio_ratings = ["AA", "BBB", "AAA", "CCC"]
risk_weights = None
check("P10 risk_weights", risk_weights, [0.3, 1.0, 0.2, 1.5])

# P11. Invert `country_to_currency` into currency -> list of countries
#      (several countries share the EUR).
country_to_currency = {"IN": "INR", "DE": "EUR", "FR": "EUR", "US": "USD"}
currency_to_countries = None
check(
    "P11 currency_to_countries",
    currency_to_countries,
    {"INR": ["IN"], "EUR": ["DE", "FR"], "USD": ["US"]},
)
