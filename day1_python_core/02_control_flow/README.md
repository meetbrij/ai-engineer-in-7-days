# Day 1 · Topic 2 — Control Flow

**Exercises in this folder**

| File | Covers |
|------|--------|
| `ex01_conditionals.py` | `if` / `elif` / `else`, nested conditions, guard clauses, conditional expression, `match` / `case` |
| `ex02_loops.py` | `for`, `while`, `range()`, `enumerate()`, `zip()`, `break`, `continue`, `pass`, loop `else`, nested loops |
| `ex03_logic_patterns.py` | accumulators (sum, count, max), factorial, prime check, Fibonacci, digit tricks, search with early exit |

---

## Blocks and indentation

Python marks blocks with **indentation**, not braces. A colon `:` opens a
block; every line in it is indented 4 spaces. Mixing tabs and spaces, or
mis-indenting one line, changes the meaning of your program — or raises
`IndentationError`.

```python
if balance > 0:
    print("in credit")  # inside the if
    status = "OK"  # inside the if
print("done")  # outside - always runs
```

## Conditionals

```python
if score >= 750:
    band = "A"
elif score >= 650:  # checked only if the previous test was False
    band = "B"
else:
    band = "C"
```

- Branches are tested **top to bottom**; the first true one wins. Order
  matters — put the most specific/strict test first.
- Any value can be a condition (truthiness): `if items:` means "if not empty".
- Prefer `if x is None:` over `if x == None:` and `if flag:` over `if flag == True:`.

### Nested conditions vs guard clauses

Deep nesting is hard to read. Check the "reject" cases first and exit early
(you'll do this with `return` in functions; in loops with `continue`).

```text
# nested                               # flattened with combined conditions
if kyc_ok:                             if not kyc_ok:
    if not blocked:                        status = "KYC pending"
        if amount <= limit:            elif blocked:
            status = "approved"            status = "blocked"
                                       elif amount > limit:
                                           status = "over limit"
                                       else:
                                           status = "approved"
```

### Conditional expression (ternary)

```python
fee = 0 if is_premium else 25
```

Use it for simple either/or values. If it needs nesting, use a full `if`.

### `match` / `case` (Python 3.10+)

Structural pattern matching — like `switch` in other languages, but it can
also match shapes of data (tuples, dicts, classes).

```python
match order_type:
    case "MARKET":
        ...
    case "LIMIT" | "STOP_LIMIT":  # either value
        ...
    case _:  # default (wildcard)
        ...
```

Use `match` when you're branching on **one value against several fixed
options** or on the **structure** of data. For ranges (`>= 750`) stay with
`if/elif` (or use guards: `case n if n >= 750:`).

## Loops

### `for` — iterate over anything iterable

```python
for ch in "INFY":  # strings, lists, dicts, files, ranges...
    print(ch)
```

### `range(start, stop, step)`

`stop` is **exclusive**. `range(5)` → 0,1,2,3,4. `range(1, 11)` → 1..10.
`range(10, 0, -2)` → 10,8,6,4,2. It's lazy: `range(10**9)` uses no memory.

### `enumerate()` and `zip()`

```python
for i, ticker in enumerate(tickers, start=1):  # index + value
    ...
for ticker, price in zip(tickers, prices):  # walk two sequences together
    ...
```

Avoid `for i in range(len(items)):` — it's the classic non-Pythonic pattern.

### `while` — repeat until a condition is false

Use when you don't know the number of iterations upfront (retry until
success, read until empty, compound until target). Make sure something in
the body moves toward ending the loop, or you get an infinite loop
(`Ctrl+C` to stop).

### `break`, `continue`, `pass`

| Keyword | Effect |
|---------|--------|
| `break` | Leave the loop immediately |
| `continue` | Skip the rest of this iteration, go to the next |
| `pass` | Do nothing — a placeholder where syntax needs a statement |

### Loop `else`

A `for` or `while` can have an `else` that runs **only if the loop finished
without `break`**. Perfect for "search, and handle not-found":

```python
for n in range(2, x):
    if x % n == 0:
        print("not prime")
        break
else:
    print("prime")
```

### Nested loops

The inner loop runs fully for every outer iteration → cost is
`outer × inner`. Fine for small data; a warning sign for large data (you'll
learn dict lookups and pandas for that).

## Common logic patterns

| Pattern | Shape |
|---------|-------|
| Accumulator | `total = 0` → `total += x` in loop |
| Counter | `count = 0` → `if cond: count += 1` |
| Running max/min | start with first value (or `None`), compare and replace |
| Flag / search | `found = False` → set True and `break` (or use loop-else) |
| Factorial | `result = 1` → multiply by 1..n |
| Prime check | try divisors 2..√n; any divides → not prime |
| Fibonacci | keep two previous values: `a, b = b, a + b` |

Python has built-ins for many of these (`sum`, `max`, `min`, `any`, `all`,
`math.factorial`). Write them by hand once to understand them, then use the
built-ins.

---

## Self-check questions

1. Why does the order of `elif` branches matter? Give an example where
   swapping two branches gives a wrong answer.
2. What does `range(3, 15, 4)` produce?
3. When does a loop's `else` block run?
4. Why only test divisors up to √n in a prime check?
5. When would you choose `while` over `for`?
