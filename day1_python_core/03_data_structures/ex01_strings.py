"""Day 1 - Topic 3 - Exercise 1: Strings.

Run (from the repo root):
uv run day1_python_core/03_data_structures/ex01_strings.py

PART 1 (LEARN)    Read the code and comments, run it, change values, observe.
PART 2 (PRACTICE) Replace every `None` placeholder with your own code.
                  Re-run until every line in the scorecard says PASS.
"""

# =============================================================================
# PART 1 - LEARN
# =============================================================================
print("=" * 70)
print("PART 1 - LEARN: strings")
print("=" * 70)

# --- 1.1 Indexing ------------------------------------------------------------
isin = "INE009A01021"  # an ISIN code: country(2) + issuer(4) + ... + check(1)
print("\n1.1 Indexing")
print("first char :", isin[0])  # I
print("last char  :", isin[-1])  # 1  (negative index counts from the end)
print("length     :", len(isin))  # 12
# isin[12] -> IndexError: valid indexes are 0..11

# --- 1.2 Slicing [start:stop:step] - stop is EXCLUSIVE -----------------------
print("\n1.2 Slicing")
print("country    :", isin[:2])  # IN   (from start to index 2)
print("issuer     :", isin[2:6])  # E009
print("check digit:", isin[-1:])  # 1
print("all but chk:", isin[:-1])  # everything except the last char
print("reversed   :", isin[::-1])
print("every 3rd  :", isin[::3])
print("past end ok:", isin[10:99])  # slicing never raises IndexError

# --- 1.3 Immutability --------------------------------------------------------
print("\n1.3 Immutability")
code = "nse"
# code[0] = "N"         # TypeError: 'str' object does not support item assignment
code_upper = code.upper()  # methods return a NEW string
print(code, "->", code_upper)  # original unchanged

# --- 1.4 Cleaning and case ---------------------------------------------------
print("\n1.4 Cleaning and case")
raw_name = "   aSHa   mEHTA \n"
clean_name = raw_name.strip().title()  # methods can be CHAINED
print(repr(raw_name), "->", repr(clean_name))  # repr() shows hidden chars
# casefold() is the safest for case-insensitive comparisons:
print("Equal ignoring case?", "STRASSE".casefold() == "strasse".casefold())

# --- 1.5 Searching -----------------------------------------------------------
print("\n1.5 Searching")
narration = "NEFT CR from ACME CORP ref 88213 ACME"
print("'ACME' in narration :", "ACME" in narration)
print("find('ACME')        :", narration.find("ACME"))  # first index, -1 if none
print("find('XYZ')         :", narration.find("XYZ"))  # -1
print("count('ACME')       :", narration.count("ACME"))
print("startswith('NEFT')  :", narration.startswith("NEFT"))
print("endswith(('CORP', 'ACME')):", narration.endswith(("CORP", "ACME")))
# narration.index("XYZ") would RAISE ValueError instead of returning -1.

# --- 1.6 Replace, prefix, suffix ---------------------------------------------
print("\n1.6 Replace")
amount_text = "INR 1,25,000.00"  # Indian digit grouping
numeric = amount_text.removeprefix("INR ").replace(",", "")
print(amount_text, "->", numeric, "->", float(numeric))
print("report_2026.csv".removesuffix(".csv"))

# --- 1.7 split and join ------------------------------------------------------
print("\n1.7 split / join")
csv_line = "TXN-77,2026-11-05,INFY,BUY,250,1842.75"
fields = csv_line.split(",")  # -> list of strings
print(fields)
txn_id, trade_date, ticker, side, qty, price = fields  # unpack into names
print(f"{side} {qty} {ticker} @ {price} on {trade_date}")
print(" | ".join(fields))  # join is called on the SEPARATOR
print("a  b   c".split())  # no argument: split on any whitespace run
print("2026-11-05".split("-", maxsplit=1))  # limit the number of splits

# --- 1.8 Validation helpers --------------------------------------------------
print("\n1.8 Validation")
print("'12345'.isdigit() :", "12345".isdigit())
print("'12.5'.isdigit()  :", "12.5".isdigit())  # False - '.' is not a digit
print("'INFY'.isalpha()  :", "INFY".isalpha())
print("'AC1001'.isalnum():", "AC1001".isalnum())
print("'   '.isspace()   :", "   ".isspace())

# --- 1.9 Padding and masking -------------------------------------------------
print("\n1.9 Padding / masking")
print("42".zfill(6))  # 000042
card = "4111111111111111"
masked = "*" * (len(card) - 4) + card[-4:]  # str * int repeats
print(masked)

# --- 1.10 Iterating and building strings efficiently -------------------------
print("\n1.10 Building strings")
words = ["net", "asset", "value"]
initials = ""
for word in words:
    initials += word[0].upper()
print(initials)  # NAV
# For many pieces, collect in a list then join once (faster than repeated +=):
parts = []
for i in range(1, 6):
    parts.append(f"Q{i}")
print(", ".join(parts))

# --- 1.11 Escape sequences and raw strings -----------------------------------
print("\n1.11 Escapes")
print("Tab:\tafter tab | Newline next:\nsecond line")
print(r"Raw string keeps backslashes: C:\new\table")  # handy for regex & paths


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

ifsc = "HDFC0001234"  # bank code (4) + "0" + branch code (6)

# P1. Slice out the bank code (first 4 chars) and branch code (last 6).
bank_code = None
branch_code = None
check("P1 bank_code", bank_code, "HDFC")
check("P1 branch_code", branch_code, "001234")

# P2. Validate the IFSC: 11 chars long, first 4 alphabetic, 5th char is "0".
#     One boolean expression.
ifsc_valid = None
check(
    "P2 ifsc_valid is True",
    None if ifsc_valid is None else (ifsc_valid is True),
    True,
)

# P3. Clean this messy client name to "Rahul K Sharma":
#     strip spaces, collapse the multiple inner spaces, title-case.
#     Hint: split() with no args, then " ".join(...).
messy = "   rahul    k   SHARMA  "
clean = None
check("P3 clean", clean, "Rahul K Sharma")

# P4. Convert the Indian-formatted amount to a float.
inr_text = "Rs. 12,34,567.89"
inr_value = None
check("P4 inr_value", inr_value, 1234567.89)

# P5. Mask a PAN-like ID: keep the first 2 and last 2 chars, replace the
#     middle with "*" (same length).
pan = "ABCDE1234F"
masked_pan = None
check("P5 masked_pan", masked_pan, "AB******4F")

# P6. Parse this pipe-delimited log line. Extract the level and the
#     latency in ms as an int (strip the "ms").
log_line = "2026-11-05T10:15:02Z|WARN|payments-api|latency=842ms"
log_level = None
latency_ms = None
check("P6 log_level", log_level, "WARN")
check("P6 latency_ms", latency_ms, 842)

# P7. Count the vowels (a, e, i, o, u - any case) in the sentence with a loop.
sentence = "Equity markets rallied on strong earnings"
vowel_count = None
check("P7 vowel_count", vowel_count, 13)

# P8. Is the phrase a palindrome if you ignore spaces and case?
phrase = "Never odd or even"
is_phrase_palindrome = None
check(
    "P8 is_phrase_palindrome is True",
    None if is_phrase_palindrome is None else (is_phrase_palindrome is True),
    True,
)

# P9. Turn a snake_case key into "Title Case" for a report header.
key = "net_asset_value_per_unit"
header = None
check("P9 header", header, "Net Asset Value Per Unit")

# P10. Build an acronym from the words (first letter of each, upper-case).
org = "securities and exchange board of india"
acronym = None
check("P10 acronym", acronym, "SAEBOI")

# P11. Find the position of the SECOND "|" in the string.
#      Hint: str.find takes an optional start index.
record = "C001|Asha Mehta|Moderate|4250000"
second_pipe = None
check("P11 second_pipe", second_pipe, 15)
