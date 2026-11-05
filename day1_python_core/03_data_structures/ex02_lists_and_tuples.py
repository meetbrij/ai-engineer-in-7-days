"""Day 1 - Topic 3 - Exercise 2: Lists and tuples.

Run (from the repo root):
uv run day1_python_core/03_data_structures/ex02_lists_and_tuples.py

PART 1 (LEARN)    Read the code and comments, run it, change values, observe.
PART 2 (PRACTICE) Replace every `None` placeholder with your own code.
                  Re-run until every line in the scorecard says PASS.
"""

import copy

# =============================================================================
# PART 1 - LEARN
# =============================================================================
print("=" * 70)
print("PART 1 - LEARN: lists and tuples")
print("=" * 70)

# --- 1.1 Creating lists ------------------------------------------------------
watchlist = ["INFY", "TCS", "HDFC"]  # ordered, mutable, allows duplicates
mixed = ["INFY", 250, 1842.75, True]  # can mix types (usually avoid)
empty = []
from_range = list(range(1, 6))
from_string = list("ABC")
print("\n1.1 Creating")
print(watchlist, mixed, empty, from_range, from_string)

# --- 1.2 Indexing and slicing (same rules as strings) ------------------------
print("\n1.2 Indexing / slicing")
prices = [101.5, 102.0, 99.8, 103.2, 104.9, 100.1]
print("first:", prices[0], "| last:", prices[-1])
print("first 3:", prices[:3], "| last 2:", prices[-2:])
print("every other:", prices[::2])

# --- 1.3 Adding items --------------------------------------------------------
print("\n1.3 Adding")
watchlist.append("ITC")  # add ONE item at the end
watchlist.insert(0, "RELIANCE")  # insert at a position
watchlist.extend(["WIPRO", "LT"])  # add MANY items from another iterable
print(watchlist)
# Gotcha: append(["A", "B"]) would add ONE item which is itself a list.

# --- 1.4 Updating and removing -----------------------------------------------
print("\n1.4 Updating / removing")
watchlist[1] = "INFOSYS"  # replace by index (lists are mutable)
watchlist.remove("LT")  # remove first matching VALUE (ValueError if absent)
last = watchlist.pop()  # remove and RETURN last item
second = watchlist.pop(1)  # remove and return item at index 1
del watchlist[0]  # delete by index, returns nothing
print("popped:", last, second, "| now:", watchlist)

# --- 1.5 Searching and info --------------------------------------------------
print("\n1.5 Searching")
sides = ["BUY", "SELL", "BUY", "BUY", "SELL"]
print("'SELL' in sides :", "SELL" in sides)
print("count('BUY')    :", sides.count("BUY"))
print("index('SELL')   :", sides.index("SELL"))  # first position
print("len / min / max / sum:", len(prices), min(prices), max(prices), sum(prices))

# --- 1.6 Sorting and reversing -----------------------------------------------
print("\n1.6 Sorting")
scores = [712, 805, 640, 780]
ranked = sorted(scores, reverse=True)  # NEW list; original untouched
print("sorted copy:", ranked, "| original:", scores)
scores.sort()  # sorts IN PLACE and returns None
print("after .sort():", scores)
# Classic bug:  scores = scores.sort()   -> scores becomes None!
scores.reverse()  # in place
print("after .reverse():", scores)

# --- 1.7 References vs copies (the #1 list bug) ------------------------------
print("\n1.7 References vs copies")
original = [1, 2, 3]
alias = original  # SAME list, two names
alias.append(4)
print("original after alias.append:", original)  # [1, 2, 3, 4] !

shallow = original.copy()  # new outer list (also: original[:] or list(original))
shallow.append(5)
print("original after copy.append :", original)  # unchanged

# Shallow copies share INNER objects:
grid = [[0, 0], [0, 0]]
shallow_grid = grid.copy()
deep_grid = copy.deepcopy(grid)
shallow_grid[0][0] = 99
print("grid after shallow inner edit:", grid)  # [[99, 0], [0, 0]] !
print("deep copy unaffected        :", deep_grid)

# Another trap: [[0] * 2] * 2 creates two references to the SAME inner list.
# Use a comprehension instead: [[0] * 2 for _ in range(2)]  (see ex04)

# --- 1.8 Tuples: immutable sequences -----------------------------------------
print("\n1.8 Tuples")
trade = ("INFY", "BUY", 250, 1842.75)  # a fixed record
print(trade[0], trade[-1], len(trade))
# trade[2] = 300  -> TypeError: tuples can't be changed
single = (5,)  # one-element tuple NEEDS the comma
not_a_tuple = 5  # parentheses alone don't make a tuple
print(type(single).__name__, type(not_a_tuple).__name__)
point = 10, 20  # parentheses are optional - the comma makes the tuple
print("point:", point)

# --- 1.9 Unpacking -----------------------------------------------------------
print("\n1.9 Unpacking")
ticker, side, qty, price = trade  # count must match exactly
print(f"{side} {qty} {ticker} @ {price}")
first, *middle, last = [10, 20, 30, 40, 50]  # * collects the rest into a list
print("first:", first, "middle:", middle, "last:", last)
ticker, _, qty, _ = trade  # _ for values you don't need

# Tuples are hashable (if their items are) -> usable as dict keys (ex03):
fx_rates = {("USD", "INR"): 83.2, ("EUR", "INR"): 90.1}
print("USD->INR:", fx_rates[("USD", "INR")])

# --- 1.10 When to use which --------------------------------------------------
# list  -> a collection of similar things you'll add to / sort / change
# tuple -> a fixed group of different things (a record), or a dict key
# Returning multiple values from a function actually returns a tuple (Topic 4).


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

closing = [1520.0, 1535.5, 1510.25, 1548.0, 1561.75, 1555.0, 1570.5]

# P1. The last 3 closing prices (a slice).
last_three = None
check("P1 last_three", last_three, [1561.75, 1555.0, 1570.5])

# P2. The closing prices in reverse order WITHOUT modifying `closing`.
reversed_closing = None
check(
    "P2 reversed_closing",
    reversed_closing,
    [1570.5, 1555.0, 1561.75, 1548.0, 1510.25, 1535.5, 1520.0],
)
check("P2 closing unchanged", closing[0] if reversed_closing else None, 1520.0)

# P3. Day-on-day changes: a list where item i = closing[i+1] - closing[i].
#     Round each change to 2 decimals. Use a loop with range().
changes = None
check("P3 changes", changes, [15.5, -25.25, 37.75, 13.75, -6.75, 15.5])

# P4. Starting from `queue`, do these steps in order:
#     append "D", insert "Z" at the front, remove "B", pop the last item.
#     Store the popped item in `popped_item`.
queue = ["A", "B", "C"]
popped_item = None
# your four lines here:

check("P4 queue", queue if popped_item is not None else None, ["Z", "A", "C"])
check("P4 popped_item", popped_item, "D")

# P5. Make an INDEPENDENT copy of `base_limits`, then set the copy's first
#     item to 0. `base_limits` must stay unchanged.
base_limits = [100, 200, 300]
my_limits = None
# your code here:

check("P5 my_limits", my_limits, [0, 200, 300])
check("P5 base_limits unchanged", base_limits if my_limits else None, [100, 200, 300])

# P6. Sort the tickers alphabetically into a NEW list, and also get the
#     top 3 scores (highest first) into another new list.
p6_tickers = ["TCS", "INFY", "WIPRO", "HCL"]
p6_scores = [64, 92, 77, 88, 51]
sorted_tickers = None
top_three_scores = None
check("P6 sorted_tickers", sorted_tickers, ["HCL", "INFY", "TCS", "WIPRO"])
check("P6 top_three_scores", top_three_scores, [92, 88, 77])

# P7. Remove duplicates from `client_ids` while KEEPING first-seen order.
#     Use a loop and a new list (sets come in ex03).
client_ids = ["C3", "C1", "C3", "C2", "C1", "C4"]
unique_ids = None
check("P7 unique_ids", unique_ids, ["C3", "C1", "C2", "C4"])

# P8. Unpack the record into ticker, qty and price (ignore exchange with _),
#     then compute value = qty * price.
p8_record = ("NSE", "INFY", 100, 1842.5)
value = None
check("P8 value", value, 184250.0)

# P9. Use star-unpacking to split `ranked_clients` into `top` (first),
#     `bottom` (last) and `rest` (everything between).
ranked_clients = ["Asha", "Ravi", "Meera", "John", "Farah"]
top = None
rest = None
bottom = None
check("P9 top", top, "Asha")
check("P9 rest", rest, ["Ravi", "Meera", "John"])
check("P9 bottom", bottom, "Farah")

# P10. Split `orders` into two lists: `buys` and `sells`, by the side field
#      (each order is a tuple: (order_id, side, qty)). Keep original order.
orders = [("O1", "BUY", 10), ("O2", "SELL", 5), ("O3", "BUY", 7), ("O4", "SELL", 2)]
buys = None
sells = None
check("P10 buys", buys, [("O1", "BUY", 10), ("O3", "BUY", 7)])
check("P10 sells", sells, [("O2", "SELL", 5), ("O4", "SELL", 2)])

# P11. Rotate the list left by 2 using slicing (no loops).
#      [1, 2, 3, 4, 5] -> [3, 4, 5, 1, 2]
p11 = [1, 2, 3, 4, 5]
rotated = None
check("P11 rotated", rotated, [3, 4, 5, 1, 2])
