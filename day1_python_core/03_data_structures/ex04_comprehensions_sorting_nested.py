"""Day 1 - Topic 3 - Exercise 4: Comprehensions, sorting with keys, nested data.

Run (from the repo root):
uv run day1_python_core/03_data_structures/ex04_comprehensions_sorting_nested.py

PART 1 (LEARN)    Read the code and comments, run it, change values, observe.
PART 2 (PRACTICE) Replace every `None` placeholder with your own code.
                  Re-run until every line in the scorecard says PASS.

`lambda` appears in the sorting examples: `lambda t: t["value"]` is a tiny
unnamed function that takes `t` and returns t["value"]. Full coverage in
Topic 4 - for now just read it as "sort by this".
"""

# =============================================================================
# PART 1 - LEARN
# =============================================================================
print("=" * 70)
print("PART 1 - LEARN: comprehensions, sorting, nested data")
print("=" * 70)

prices = [101.5, 98.2, 104.9, 99.0, 110.3]

# --- 1.1 List comprehension: [expression for item in iterable] ---------------
# Loop version:
with_gst = []
for p in prices:
    with_gst.append(round(p * 1.18, 2))
# Comprehension version - same result, one line:
with_gst_comp = [round(p * 1.18, 2) for p in prices]
print("\n1.1 List comprehension")
print(with_gst == with_gst_comp, with_gst_comp)

# --- 1.2 Filtering: [expression for item in iterable if condition] -----------
above_100 = [p for p in prices if p > 100]
print("\n1.2 Filter:", above_100)

# Conditional EXPRESSION goes before `for` (transforms every item):
labels = ["HIGH" if p > 100 else "LOW" for p in prices]
print("Labels:", labels)

# --- 1.3 Dict and set comprehensions -----------------------------------------
print("\n1.3 Dict / set comprehensions")
tickers = ["infy", "tcs", "hdfc"]
ticker_len = {t.upper(): len(t) for t in tickers}  # {key: value for ...}
print(ticker_len)
raw_sectors = ["IT", "it", "Banking", "BANKING", "fmcg"]
unique_sectors = {s.upper() for s in raw_sectors}  # {value for ...}
print(sorted(unique_sectors))
price_map = {"INFY": 1842.75, "TCS": 3911.1, "ITC": 431.2}
expensive = {t: p for t, p in price_map.items() if p > 1000}  # filter a dict
print(expensive)

# --- 1.4 Nested comprehension and the [[0]*n]*m trap -------------------------
print("\n1.4 Nested comprehension")
grid_bad = [[0] * 3] * 2  # two references to ONE inner list
grid_bad[0][0] = 9
print("bad :", grid_bad)  # [[9, 0, 0], [9, 0, 0]] !
grid_good = [[0] * 3 for _ in range(2)]  # a NEW inner list each time
grid_good[0][0] = 9
print("good:", grid_good)
# Flatten a list of lists: read left-to-right like nested for loops.
batches = [[1, 2], [3, 4, 5], [6]]
flat = [n for batch in batches for n in batch]
print("flattened:", flat)

# --- 1.5 Generator expressions: lazy, no list built --------------------------
print("\n1.5 Generator expressions")
total_value = sum(p * 10 for p in prices)  # () instead of [] - memory friendly
print(f"total value: {total_value:,.2f}")
print("any > 110?", any(p > 110 for p in prices))

# --- 1.6 sorted() with key= --------------------------------------------------
print("\n1.6 Sorting with key")
trades = [
    {"id": "T1", "ticker": "INFY", "region": "WEST", "value": 460_000},
    {"id": "T2", "ticker": "TCS", "region": "SOUTH", "value": 156_000},
    {"id": "T3", "ticker": "HDFC", "region": "WEST", "value": 980_000},
    {"id": "T4", "ticker": "ITC", "region": "NORTH", "value": 156_000},
]
by_value_desc = sorted(trades, key=lambda t: t["value"], reverse=True)
print("by value desc:", [t["id"] for t in by_value_desc])

# Multi-key sort with a tuple key: region A-Z, then value high-to-low.
# Negate a number to reverse just that part of the key.
by_region_value = sorted(trades, key=lambda t: (t["region"], -t["value"]))
print("region, -value:", [(t["region"], t["id"]) for t in by_region_value])

# Sort strings case-insensitively, or by length:
names = ["ravi", "Asha", "meera", "John"]
print(sorted(names))  # uppercase sorts before lowercase!
print(sorted(names, key=str.lower))  # case-insensitive
print(sorted(names, key=len))  # by length (stable: ties keep order)

# Sort a dict by its values -> list of (key, value) pairs:
print(sorted(price_map.items(), key=lambda kv: kv[1], reverse=True))
# max/min also take key=:
print("priciest:", max(price_map, key=price_map.get))

# --- 1.7 Nested structures - shaped like an API / LLM JSON response ----------
print("\n1.7 Nested data")
response = {
    "status": "ok",
    "data": {
        "client": {"id": "C001", "name": "Asha Mehta"},
        "accounts": [
            {
                "account_id": "AC1",
                "type": "equity",
                "holdings": [
                    {"ticker": "INFY", "qty": 250, "price": 1842.75},
                    {"ticker": "TCS", "qty": 40, "price": 3911.10},
                ],
            },
            {
                "account_id": "AC2",
                "type": "mf",
                "holdings": [
                    {"ticker": "NIFTYBEES", "qty": 500, "price": 268.4},
                ],
            },
        ],
    },
}
# Read from the outside in, one level at a time:
print("client name:", response["data"]["client"]["name"])
print("first ticker:", response["data"]["accounts"][0]["holdings"][0]["ticker"])
# Safe access for optional keys:
print("next page:", response.get("pagination", {}).get("next", "none"))

# Walk all levels with nested loops:
for account in response["data"]["accounts"]:
    acct_value = 0.0
    for h in account["holdings"]:
        acct_value += h["qty"] * h["price"]
    print(f"{account['account_id']} ({account['type']}): {acct_value:,.2f}")

# Same idea, one comprehension: every ticker across all accounts.
all_tickers = [
    h["ticker"] for acc in response["data"]["accounts"] for h in acc["holdings"]
]
print("all tickers:", all_tickers)

# --- 1.8 Choosing the right structure ----------------------------------------
# Need order + changes?            -> list      e.g. daily prices
# Fixed record / dict key?         -> tuple     e.g. ("USD", "INR")
# Uniqueness / fast "seen it?"     -> set       e.g. blocked account IDs
# Lookup by key / JSON-like record -> dict      e.g. client by ID
clients_list = [("C001", "Asha"), ("C002", "Ravi")]
clients_by_id = dict(clients_list)  # list of pairs -> dict for O(1) lookup
print("\n1.8 Right structure: C002 is", clients_by_id["C002"])


# =============================================================================
# PART 2 - PRACTICE
# =============================================================================
# Replace each `None` with your answer. Do NOT edit the check(...) lines.
# Use comprehensions where the task says so.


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

amounts = [1200, -450, 3000, -75, 0, 980, -2100]

# P1. (comprehension) Only the debits (negative amounts), as positive numbers.
debits = None
check("P1 debits", debits, [450, 75, 2100])

# P2. (comprehension) Label each amount "CR", "DR" or "NIL".
#     Hint: you can chain conditional expressions: a if x else b if y else c
amount_labels = None
check("P2 amount_labels", amount_labels, ["CR", "DR", "CR", "DR", "NIL", "CR", "DR"])

# P3. (dict comprehension) Square of each number 1..5 -> {1: 1, 2: 4, ...}
squares = None
check("P3 squares", squares, {1: 1, 2: 4, 3: 9, 4: 16, 5: 25})

# P4. (set comprehension) Unique email DOMAINS, lower-case.
emails = ["a@Bank.com", "b@bank.com", "c@fintech.io", "d@BANK.COM", "e@mail.in"]
domains = None
check("P4 domains", domains, {"bank.com", "fintech.io", "mail.in"})

# P5. (dict comprehension) Apply a 10% haircut to prices above 1000 only;
#     keep the others unchanged. Round to 2 decimals.
p5_prices = {"INFY": 1842.5, "ITC": 431.2, "TCS": 3911.1}
haircut_prices = None
check(
    "P5 haircut_prices", haircut_prices, {"INFY": 1658.25, "ITC": 431.2, "TCS": 3519.99}
)

# P6. Sort `employees` by department A-Z, then salary HIGH to LOW.
#     Store just the names in order.
employees = [
    {"name": "Asha", "dept": "Risk", "salary": 210_000},
    {"name": "Ravi", "dept": "Tech", "salary": 250_000},
    {"name": "Meera", "dept": "Risk", "salary": 240_000},
    {"name": "John", "dept": "Ops", "salary": 120_000},
    {"name": "Farah", "dept": "Tech", "salary": 250_000},
]
sorted_names = None
check("P6 sorted_names", sorted_names, ["John", "Meera", "Asha", "Ravi", "Farah"])

# P7. The top 2 products by revenue from the dict (names only, highest first).
revenue = {"Gold ETF": 52_000, "Index Fund": 91_000, "FD": 38_000, "Bond": 67_000}
top_two_products = None
check("P7 top_two_products", top_two_products, ["Index Fund", "Bond"])

# P8. (comprehension, flatten) All skus from all orders, in order.
orders = [
    {"order_id": "O1", "items": [{"sku": "A1"}, {"sku": "B2"}]},
    {"order_id": "O2", "items": []},
    {"order_id": "O3", "items": [{"sku": "C3"}]},
]
all_skus = None
check("P8 all_skus", all_skus, ["A1", "B2", "C3"])

# P9. Nested API response: compute the total market value of the
#     portfolio below (sum of qty * price across all accounts).
#     Round to 2 decimals.
p9 = response  # reuse the response dict from Part 1
total_market_value = None
check("P9 total_market_value", total_market_value, 751331.5)

# P10. Simulated LLM structured output: some records are missing "score".
#      Build a dict name -> score, using 0 for missing scores (use .get()).
llm_output = {
    "candidates": [
        {"name": "Asha", "score": 8.5},
        {"name": "Ravi"},
        {"name": "Meera", "score": 9.1},
    ]
}
scores_by_name = None
check("P10 scores_by_name", scores_by_name, {"Asha": 8.5, "Ravi": 0, "Meera": 9.1})

# P11. Revenue by region (dict region -> total value) from `trades` (Part 1),
#      then the region with the highest total.
revenue_by_region = None
top_region = None
check(
    "P11 revenue_by_region",
    revenue_by_region,
    {"WEST": 1_440_000, "SOUTH": 156_000, "NORTH": 156_000},
)
check("P11 top_region", top_region, "WEST")

# P12. Choose the right structure. For each scenario, set the variable to
#      one of the strings "list", "tuple", "set" or "dict".
#      a) Checking 1M incoming transaction IDs against a sanctions ID list
#      b) Looking up a client's details by client ID
#      c) The (latitude, longitude) of a branch, used as a dict key
#      d) Daily closing prices you'll append to and sort
choice_a = None
choice_b = None
choice_c = None
choice_d = None
check("P12 a", choice_a, "set")
check("P12 b", choice_b, "dict")
check("P12 c", choice_c, "tuple")
check("P12 d", choice_d, "list")
