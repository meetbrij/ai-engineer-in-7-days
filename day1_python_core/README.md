# Day 1 — Python Core

Everything you need from Python to build the rest of the week, written for
someone who already programs (examples compare with JavaScript where it
helps). Read top to bottom. Expect a full day.

## How to use this page

There are two kinds of hands-on boxes:

> **Try it** — copy the snippet into `playground/scratch.py`, run it with
> `uv run playground/scratch.py`, and **predict the output before you look**.
> Then open the *Output* fold under the snippet to check yourself.

> **Practice** — open the named file in `practice/`, read the problem,
> write the function, and run its tests until they pass.
> A worked answer for every problem is in `solutions/` (look only after a real attempt).

`playground/` is git-ignored, so it's your scratch space: overwrite
`scratch.py` freely, or keep several files.

## Contents

1. [Setup](#1-setup)
2. [Python for JavaScript developers](#2-python-for-javascript-developers)
3. [Variables and data types](#3-variables-and-data-types)
4. [Type casting and truthiness](#4-type-casting-and-truthiness)
5. [Operators](#5-operators)
6. [Strings and f-strings](#6-strings-and-f-strings)
7. [User input, comments and PEP 8](#7-user-input-comments-and-pep-8)
8. [Functions](#8-functions) — practice starts here
9. [Conditionals](#9-conditionals)
10. [Loops and classic patterns](#10-loops-and-classic-patterns)
11. [Data structures](#11-data-structures)
12. [Functions, part 2: closures, generators, map/filter](#12-functions-part-2-closures-generators-mapfilter)
13. [Classes](#13-classes)
14. [Day 1 checklist](#14-day-1-checklist)

---

## 1. Setup

### Install uv and Python

**uv** is the one tool we use for Python versions, virtual environments,
packages and running code.

```bash
# macOS / Linux
curl -LsSf https://astral.sh/uv/install.sh | sh     # or: brew install uv

uv python install 3.13
uv --version
```

### Create the environment for this repo

```bash
cd ai-engineer-in-7-days
uv sync                     # creates .venv and installs dev tools (ruff, pytest)
mkdir -p playground
```

| You want to... | Command |
|----------------|---------|
| Run a file | `uv run path/to/file.py` |
| Open the Python REPL | `uv run python` (exit with `exit()` or Ctrl+D) |
| Add a package | `uv add httpx` (updates `pyproject.toml` and `uv.lock`) |
| Add a dev-only package | `uv add --dev mypy` |
| Lint / format | `uv run ruff check .` / `uv run ruff format .` |
| Run tests | `uv run pytest path/to/file_or_folder` |

A **virtual environment** (`.venv/`) is a private Python install for this
project only, like `node_modules` plus its own interpreter. `pyproject.toml`
is the `package.json`, `uv.lock` is the `package-lock.json`. Commit both;
never commit `.venv/`.

### VS Code

1. Copy the editor settings once:
   `mkdir -p .vscode && cp vscode-settings/*.json .vscode/`
2. Install the recommended extensions when prompted: **Python**, **Pylance**, **Ruff**.
3. `Cmd+Shift+P` → *Python: Select Interpreter* → `./.venv/bin/python`.

Format-on-save with ruff is now on.

### How practice files work

Each practice file contains the problem statement, a function with an empty
body, and tests underneath:

```python
def fizz_buzz(n: int) -> list[str]:
    """Problem statement lives here."""
    raise NotImplementedError("Write your solution")  # <- replace this line


def test_example():
    assert fizz_buzz(3) == ["1", "2", "Fizz"]
```

Run one file's tests:

```bash
uv run pytest day1_python_core/practice/p04_fizz_buzz.py
```

Every function whose name starts with `test_` is a test. pytest runs it and
reports **passed** if every `assert` holds. Red output shows what was
expected vs what your code returned. You'll write your own tests on Day 2.
Many problems are based on LeetCode problems; the file links the original if
you want to submit there too.

---

## 2. Python for JavaScript developers

| JavaScript | Python | Note |
|------------|--------|------|
| `{ ... }` blocks, `;` | `:` + 4-space indentation | Indentation **is** the syntax |
| `let x = 1` / `const` | `x = 1` | No declaration keyword; constants are `UPPER_CASE` by convention |
| `null`, `undefined` | `None` | One "no value" |
| `true` / `false` | `True` / `False` | Capitalised |
| `&&` `\|\|` `!` | `and` `or` `not` | |
| `===` | `==` | Python `==` never coerces types: `1 == "1"` is `False` |
| `x ?? d` | `x if x is not None else d` | No `??` operator |
| `` `Hi ${name}` `` | `f"Hi {name}"` | f-strings |
| `console.log(a, b)` | `print(a, b)` | |
| `arr.length` | `len(arr)` | `len()` works on every collection |
| `Array` | `list` | `[1, 2, 3]` |
| `Object` / `Map` | `dict` | `{"a": 1}`; keys can be any immutable value |
| `Set` | `set` | `{1, 2, 3}` |
| — | `tuple` | Immutable list: `(1, 2)` |
| `function f(a, b = 2) {}` | `def f(a, b=2):` | |
| `(x) => x * 2` | `lambda x: x * 2` | Single expression only |
| `for (const x of arr)` | `for x in arr:` | No C-style `for (;;)` loop |
| `i++` | `i += 1` | No `++` / `--` |
| `Math.floor(7 / 2)` | `7 // 2` | `/` always returns a float |
| `try / catch` | `try / except` | Day 2 |
| `import x from "y"` | `from y import x` | |
| `[]` and `{}` are truthy | empty `[]`, `{}`, `""`, `0` are **falsy** | Big gotcha |
| `arr.sort()` sorts as strings | `sorted(nums)` sorts numerically | Python compares real values |

---

## 3. Variables and data types

A variable is a **name bound to a value**. Values have types; names don't.

| Type | Examples | Notes |
|------|----------|-------|
| `int` | `42`, `-7`, `1_000_000` | Unlimited size (no `Number.MAX_SAFE_INTEGER`) |
| `float` | `3.14`, `2.5e-3` | 64-bit, same as JS numbers |
| `str` | `"hi"`, `'hi'`, `"""multi-line"""` | Immutable Unicode text |
| `bool` | `True`, `False` | A subclass of `int` (`True == 1`) |
| `NoneType` | `None` | Test with `is None` |

> **Try it**

```python
order_id = 1001
price = 499.99
customer = "Asha"
in_stock = True
coupon = None

print(type(order_id), type(price), type(customer))
print(type(in_stock), type(coupon))
print(isinstance(price, float))

big = 2**100  # ints never overflow
print(big)

qty, unit_price = 3, 19.5  # assign several names at once
qty, unit_price = unit_price, qty  # swap without a temp variable
print(qty, unit_price)
```

<details><summary>Output</summary>

```text
<class 'int'> <class 'float'> <class 'str'>
<class 'bool'> <class 'NoneType'>
True
1267650600228229401496703205376
19.5 3
```
</details>

**Naming (PEP 8):** `snake_case` for variables and functions, `UPPER_CASE`
for constants, `PascalCase` for classes. Don't shadow built-ins: avoid naming
things `list`, `dict`, `str`, `id`, `type`, `sum`, `input`.

**Floats and money.** `0.1 + 0.2 == 0.3` is `False` in Python too. For money,
use `decimal.Decimal` (pass it strings) or store integer cents/paise.

> **Try it**

```python
from decimal import Decimal

print(0.1 + 0.2)
print(Decimal("0.1") + Decimal("0.2"))
print(Decimal("19.99") * 3)
```

<details><summary>Output</summary>

```text
0.30000000000000004
0.3
59.97
```
</details>

**Names are references.** `b = a` doesn't copy anything; both names point
at the same object. That only matters for **mutable** values (`list`, `dict`,
`set`), which you'll meet in section 11. `int`, `float`, `str`, `bool`,
`tuple` are immutable: "changing" one creates a new object.

---

## 4. Type casting and truthiness

Data from files, APIs, forms and `input()` arrives as **strings**. Convert it
explicitly; Python never converts implicitly (`"3" + 4` is a `TypeError`, not
`"34"`).

| Call | Result | Notes |
|------|--------|-------|
| `int("42")` | `42` | `int("4.2")` → `ValueError` |
| `int(4.99)` | `4` | Truncates toward zero, doesn't round |
| `float("4.2")` | `4.2` | |
| `str(42)` | `"42"` | |
| `int(float("4.2"))` | `4` | Two steps for decimal strings |
| `round(2.5)` | `2` | Rounds half to **even** ("banker's rounding") |
| `round(3.14159, 2)` | `3.14` | |
| `bool(x)` | `True`/`False` | See truthiness below |

**Truthiness.** Falsy values: `False`, `None`, `0`, `0.0`, `""`, `[]`, `{}`,
`set()`, `()`. Everything else is truthy, including `"0"`, `"False"` and
`[0]`. Unlike JavaScript, **empty collections are falsy**, so `if items:`
means "if the list is not empty".

> **Try it**

```python
qty_text = "12"
price_text = "7.50"
print(qty_text * 2)  # string repetition!
print(int(qty_text) * float(price_text))
print(int(-3.9), round(2.5), round(3.5), round(2.675, 2))
print(bool(""), bool("0"), bool([]), bool([0]), bool(None))
```

<details><summary>Output</summary>

```text
1212
90.0
-3 2 4 2.67
False True False True False
```

`round(2.675, 2)` gives `2.67` because the float closest to 2.675 is
slightly below it. Another reason to use `Decimal` for money.
</details>

---

## 5. Operators

| Kind | Operators |
|------|-----------|
| Arithmetic | `+ - * /` (always float) `//` (floor division) `%` (remainder) `**` (power) |
| Comparison | `== != < <= > >=`, chainable: `0 <= x < 10` |
| Logical | `and or not`. They short-circuit and return an operand, like `&&`/`\|\|` |
| Assignment | `= += -= *= /= //= %= **=`, walrus `:=` (assign inside an expression) |
| Membership | `in`, `not in`: works on strings, lists, sets, dict keys |
| Identity | `is`, `is not`: same object. Use only for `None` (`x is None`) |

**Floor division and `%` with negatives** differ from JavaScript: `//`
rounds **down**, and `%` takes the sign of the divisor.

> **Try it**

```python
print(7 / 2, 7 // 2, 7 % 2, 2**10)
print(-7 // 2, -7 % 2)  # JS: Math.trunc(-7/2) = -3, -7 % 2 = -1
print(divmod(125, 60))  # (quotient, remainder) in one go

minutes = 135
print(f"{minutes // 60}h {minutes % 60}m")

age = 34
print(18 <= age < 60)  # chained comparison

nickname = ""
print(nickname or "Guest")  # `or` returns the first truthy operand
print(None and "never evaluated")  # `and` returns the first falsy one

print("@" in "a@shop.com", 3 not in [1, 2])
print(2 + 3 * 4, (2 + 3) * 4, -(2**2), 2**3**2)
```

<details><summary>Output</summary>

```text
3.5 3 1 1024
-4 1
(2, 5)
2h 15m
True
Guest
None
True True
14 20 -4 512
```

`2**3**2` is `2**(3**2)`: `**` groups right to left.
</details>

**Precedence (high to low):** `**` → unary `-` → `* / // %` → `+ -` →
comparisons, `in`, `is` → `not` → `and` → `or`. Use parentheses when unsure.

**`or` as a default is risky for numbers:** `qty or 1` turns a real `0`
into `1`. If `0` is valid, write `qty if qty is not None else 1`.

---

## 6. Strings and f-strings

Strings are immutable sequences. Index from 0; negative indexes count from
the end. **Slicing** `s[start:stop:step]` excludes `stop` and never raises
for out-of-range bounds.

```text
 s = "SHIPMENT"
       S  H  I  P  M  E  N  T
index  0  1  2  3  4  5  6  7
neg   -8 -7 -6 -5 -4 -3 -2 -1
```

> **Try it**

```python
s = "SHIPMENT"
print(s[0], s[-1], len(s))
print(s[:4], s[4:], s[1:4], s[::-1], s[::2])
print(s[5:100])  # out-of-range slice is fine

raw = "   Asha   MEHTA  "
print(repr(raw.strip()), raw.strip().title())
print("a  b   c".split(), "2026-11-05".split("-"))
print(" | ".join(["id", "name", "city"]))
print("invoice_042.pdf".removesuffix(".pdf").replace("_", "-"))
print("refund" in "Refund requested".lower(), "ERR-404".startswith("ERR"))
print("hello".find("l"), "hello".find("z"), "hello".count("l"))
print("123".isdigit(), "12.5".isdigit(), "abc".isalpha())
```

<details><summary>Output</summary>

```text
S T 8
SHIP MENT HIP TNEMPIHS SIMN
ENT
'Asha   MEHTA' Asha   Mehta
['a', 'b', 'c'] ['2026', '11', '05']
id | name | city
invoice-042
True True
2 -1 2
True False True
```
</details>

| Need | Method |
|------|--------|
| Trim whitespace | `strip()`, `lstrip()`, `rstrip()` |
| Case | `lower()`, `upper()`, `title()`, `casefold()` (best for comparing) |
| Search | `in`, `find()` (−1 if missing), `index()` (raises), `count()`, `startswith()`, `endswith()` |
| Replace | `replace(old, new)`, `removeprefix()`, `removesuffix()` |
| Split / join | `split(sep)`, `"sep".join(list_of_str)`, `splitlines()` |
| Check | `isdigit()`, `isalpha()`, `isalnum()`, `isspace()` |

`join` is called on the **separator**, and every item must already be a
`str`.

### f-strings

Put `f` before the quotes and any expression inside `{}`. After a colon comes
the **format spec**: `{value:[fill][align][width][,][.precision][type]}`.

> **Try it**

```python
item, qty, price, rate = "Headphones", 3, 1499.5, 0.0825
total = qty * price

print(f"{qty} x {item} = {total}")
print(f"{total:.2f} | {total:,.2f} | {rate:.1%} | {qty:03d}")
print(f"[{item:<12}] [{item:>12}] [{item:^12}] [{'*':*^5}]")
print(f"{total=}, {rate=:.2%}")  # debug form: shows the expression too
print(f"{item.upper()} costs {price * 1.18:,.0f} with GST")

header = f"{'Item':<12}{'Qty':>5}{'Price':>10}"
row = f"{item:<12}{qty:>5}{price:>10.2f}"
print(header)
print(row)
```

<details><summary>Output</summary>

```text
3 x Headphones = 4498.5
4498.50 | 4,498.50 | 8.2% | 003
[Headphones  ] [  Headphones] [ Headphones ] [*****]
total=4498.5, rate=8.25%
HEADPHONES costs 1,769 with GST
Item          Qty     Price
Headphones      3   1499.50
```
</details>

Older styles you'll see in legacy code: `"Hi %s" % name` and
`"Hi {}".format(name)`. Read them, but write f-strings.

---

## 7. User input, comments and PEP 8

### input()

`input(prompt)` waits for a line from the keyboard and **always returns a
`str`**. Convert it yourself. Validating bad input properly needs
`try/except` (Day 2).

> **Try it** (interactive, so type your own answers)

```python
name = input("Your name: ").strip().title()
nights = int(input("Nights: "))
rate = float(input("Rate per night: "))
print(f"{name}, your stay costs {nights * rate:,.2f}")
```

### Comments and docstrings

- `#` comments explain **why**, not what. `x += 1  # add 1` is noise;
  `x += 1  # API pages are 1-based` is useful.
- A **docstring** is a string literal as the first statement of a module,
  function or class. Editors and `help()` show it. Use triple double quotes.
- Delete commented-out code; Git remembers it.

### PEP 8 and ruff

PEP 8 is Python's style guide: 4-space indents, spaces around operators and
after commas, no spaces inside brackets, two blank lines between top-level
functions and classes, imports at the top, `snake_case` names. Our line
length is 88 (ruff's default). You don't memorise it; **ruff** enforces it.

> **Try it.** Paste this into `playground/scratch.py`. It runs, but breaks
> several rules:

```python
import os, sys
orderTotal=1500
isVip=True
discountCode=None
if isVip==True: orderTotal=orderTotal*0.9
if discountCode==None: print(f"No discount code. Total: {orderTotal:.2f}")
```

1. Run `uv run ruff check playground/scratch.py` and read each error code.
2. Fix them **by hand**: rename to snake_case, use `is None` and plain `if is_vip:`,
   one import per line (or delete unused ones), one statement per line.
3. Run `uv run ruff format playground/scratch.py` and see what else changes.
4. Done when `ruff check` prints `All checks passed!`.

`uv run ruff check --fix` auto-fixes the safe ones. Use it once you know
what the rules mean.

---

## 8. Functions

Functions come early because every practice problem is a function.

```python
def order_total(price: float, qty: int = 1) -> float:
    """Return price * qty."""
    return price * qty
```

- `def name(params):` + indented body. No braces, no `function` keyword.
- `price: float` and `-> float` are **type hints**. Python doesn't enforce
  them at runtime (think TypeScript types that vanish at compile time), but
  your editor and tools use them to catch bugs. Write them anyway.
- No `return` (or a bare `return`) means the function returns `None`.
- Return several values by returning a tuple: `return low, high`. The caller
  can unpack it: `low, high = bounds(nums)`.

### Arguments

| Kind | Syntax | JS equivalent |
|------|--------|---------------|
| Positional | `f(10, 2)` | same |
| Keyword | `f(qty=2, price=10)` | options object `f({qty: 2})` |
| Default | `def f(qty=1)` | `function f(qty = 1)` |
| Keyword-only | `def f(price, *, tax=0.0)`: everything after `*` must be passed by name | — |
| Variable positional | `def f(*args)`: extra positionals arrive as a **tuple** | rest params `...args` |
| Variable keyword | `def f(**kwargs)`: extra keywords arrive as a **dict** | — |
| Unpack into a call | `f(*my_list, **my_dict)` | spread `f(...arr)` |

Order in a signature: `def f(a, b=2, *args, c, d=4, **kwargs)`.

> **Try it**

```python
def greet(name: str, greeting: str = "Hello", *, shout: bool = False) -> str:
    msg = f"{greeting}, {name}!"
    return msg.upper() if shout else msg


print(greet("Ravi"))
print(greet("Ravi", "Welcome"))
print(greet(greeting="Hi", name="Meera"))
print(greet("Meera", shout=True))
# greet("Meera", "Hi", True)  -> TypeError: shout is keyword-only


def summarize(*amounts: float, currency: str = "USD", **tags: str) -> str:
    return f"{len(amounts)} items, {sum(amounts):.2f} {currency}, tags={tags}"


print(summarize(10, 20.5, 4.5))
print(summarize(99, currency="EUR", channel="web", promo="BF26"))
cart = [5.0, 7.5]
print(summarize(*cart, **{"currency": "INR"}))


def min_max(nums: list[int]) -> tuple[int, int]:
    return min(nums), max(nums)


low, high = min_max([7, 2, 9, 4])
print(low, high)
```

<details><summary>Output</summary>

```text
Hello, Ravi!
Welcome, Ravi!
Hi, Meera!
HELLO, MEERA!
3 items, 35.00 USD, tags={}
1 items, 99.00 EUR, tags={'channel': 'web', 'promo': 'BF26'}
2 items, 12.50 INR, tags={}
2 9
```
</details>

### The mutable-default trap

Default values are evaluated **once**, when the function is defined, not on
every call. A mutable default (`[]`, `{}`) is shared between calls:

> **Try it**

```python
def add_item_bad(item, basket=[]):
    basket.append(item)
    return basket


def add_item(item, basket=None):
    if basket is None:  # the standard fix
        basket = []
    basket.append(item)
    return basket


print(add_item_bad("apple"), add_item_bad("pear"))
print(add_item("apple"), add_item("pear"))
```

<details><summary>Output</summary>

```text
['apple', 'pear'] ['apple', 'pear']
['apple'] ['pear']
```
</details>

### Scope

Python looks names up in **L**ocal → **E**nclosing function →
**G**lobal (module) → **B**uilt-in order (LEGB).

- Functions create a scope; **`if`, `for`, `while` do not**. There is no
  block scope like `let`: a variable assigned inside a loop is still
  visible after it.
- Assigning to a name inside a function makes it local. To rebind a
  module-level name use `global` (rarely a good idea). To rebind an
  enclosing function's name use `nonlocal` (section 12).

> **Try it**

```python
TAX_RATE = 0.18  # module-level (global) constant


def with_tax(amount: float) -> float:
    return round(amount * (1 + TAX_RATE), 2)  # reading a global is fine


for i in range(3):
    last_seen = i
print(i, last_seen)  # both still exist after the loop

print(with_tax(100))
```

<details><summary>Output</summary>

```text
2 2
118.0
```
</details>

### Docstrings and lambda

> **Try it**

```python
def shipping_days(distance_km: float, express: bool = False) -> int:
    """Estimate delivery days.

    Args:
        distance_km: Distance from the warehouse.
        express: Halve the estimate for express shipping.

    Returns:
        Whole days, at least 1.
    """
    days = max(1, round(distance_km / 500))
    return max(1, days // 2) if express else days



print(shipping_days(1800), shipping_days(1800, express=True))
print(sorted(["kiwi", "fig", "banana"], key=lambda s: len(s)))
```

<details><summary>Output</summary>

```text
4 2
['fig', 'kiwi', 'banana']
```
</details>

`lambda` is a one-expression anonymous function. Use it inline (for
`sorted(key=...)`, `max(key=...)`); if you'd assign it to a name, write a
`def` instead (that's what ruff's E731 rule says).

> **Practice** (basics, operators, f-strings, functions)
>
> - `p01_convert_temperature.py`: arithmetic and rounding
> - `p02_format_duration.py`: `//` and `%` to split seconds into h/m/s
> - `p03_receipt_line.py`: f-string formatting with keyword-only arguments
>
> `uv run pytest day1_python_core/practice/p01_convert_temperature.py`

---

## 9. Conditionals

```python
if score >= 90:
    grade = "A"
elif score >= 75:  # only checked if the test above was False
    grade = "B"
else:
    grade = "C"
```

- Branches are tested top to bottom and the first true one wins, so put the
  strictest test first.
- No parentheses needed around the condition, and no `else if`: it's `elif`.
- Any value works as a condition (truthiness): `if errors:` means
  "if the list isn't empty".

### Nested vs flat

Deep nesting pushes the happy path to the right. Handle the reject cases
first and keep one flat chain. Inside functions, return early (a *guard
clause*):

> **Try it**

```python
def can_checkout(logged_in: bool, cart_items: int, address_ok: bool) -> str:
    if not logged_in:
        return "login required"
    if cart_items == 0:
        return "cart is empty"
    if not address_ok:
        return "add an address"
    return "ok"


print(can_checkout(True, 3, True), "|", can_checkout(True, 0, True))
```

<details><summary>Output</summary>

```text
ok | cart is empty
```
</details>

### Conditional expression (ternary)

JS `cond ? a : b` is Python `a if cond else b`:

```python
fee = 0 if is_member else 49
```

### match / case

Structural pattern matching (Python 3.10+). It works like `switch`, without
fall-through, and it can also match the **shape** of data.

> **Try it**

```python
def describe(event):
    match event:
        case "ping":
            return "pong"
        case "start" | "resume":  # either value
            return "running"
        case ("move", x, y):  # tuple with 3 items, captures x and y
            return f"moving to {x},{y}"
        case {"type": "order", "id": order_id}:  # dict with these keys
            return f"order {order_id}"
        case int(n) if n < 0:  # type pattern + guard
            return "negative number"
        case _:  # wildcard / default
            return "unknown"


for e in ["ping", "resume", ("move", 3, 4), {"type": "order", "id": 7}, -5, 3.2]:
    print(describe(e))
```

<details><summary>Output</summary>

```text
pong
running
moving to 3,4
order 7
negative number
unknown
```
</details>

Use `match` when you branch on one value against fixed options, or on the
structure of data (great for JSON from APIs and LLMs later). For ranges like
`>= 90`, `if/elif` is clearer.

> **Practice**
>
> - `p04_fizz_buzz.py`: branch order matters (LeetCode 412)
> - `p05_http_status_category.py`: `match` with `|` patterns and guards

---

## 10. Loops and classic patterns

### for: iterate over anything

`for x in iterable:` iterates **values**, like JS `for...of`. Strings, lists,
tuples, sets, dicts (keys), files, ranges are all iterable.

### range(start, stop, step)

`stop` is excluded: `range(5)` gives 0..4, `range(1, 6)` gives 1..5, and
`range(10, 0, -3)` gives 10, 7, 4, 1. It's lazy: `range(10**9)` uses no
memory.

### enumerate and zip

```python
for i, name in enumerate(names, start=1):  # index + value
    ...
for name, score in zip(names, scores, strict=True):  # walk in lockstep
    ...
```

Avoid `for i in range(len(items)):` when you only need the values or the
index plus value. `zip(..., strict=True)` raises an error if lengths differ,
instead of silently dropping items.

### while, break, continue, pass, and loop-else

| Keyword | Effect |
|---------|--------|
| `while cond:` | Repeat while `cond` is truthy. Use when the iteration count is unknown |
| `break` | Leave the loop now |
| `continue` | Skip to the next iteration |
| `pass` | Do nothing: a placeholder where a statement is required |
| `for ... else:` / `while ... else:` | The `else` block runs only if the loop **didn't** `break` |

> **Try it**

```python
for n in range(1, 4):
    print(n, end=" ")  # end=" " instead of a newline
print()

cities = ["Pune", "Oslo", "Lima"]
temps = [31, -2, 19]
for i, (city, t) in enumerate(zip(cities, temps, strict=True), start=1):
    print(f"{i}. {city:<5} {t:>3}°C")

attempt = 0
while True:
    attempt += 1
    if attempt < 3:
        continue  # pretend attempts 1 and 2 failed
    print("succeeded on attempt", attempt)
    break

for code in ["A1", "B2", "C3"]:
    if code == "Z9":
        print("found")
        break
else:
    print("Z9 not found")  # runs because no break happened

for row in range(1, 4):  # nested loops: inner runs fully for each outer
    print(" ".join(f"{row * col:2d}" for col in range(1, 5)))
```

<details><summary>Output</summary>

```text
1 2 3 
1. Pune   31°C
2. Oslo   -2°C
3. Lima   19°C
succeeded on attempt 3
Z9 not found
 1  2  3  4
 2  4  6  8
 3  6  9 12
```
</details>

The last line uses a *generator expression* inside `join`. More on those in
section 11.

### Classic patterns

These come up in every coding interview. Write them by hand once, then use
the built-ins (`sum`, `max`, `min`, `any`, `all`, `math.factorial`).

| Pattern | Shape |
|---------|-------|
| Accumulator | `total = 0` then `total += x` in the loop |
| Counter | `count = 0` then `if cond: count += 1` |
| Running max | start from the **first** item, not 0 (all-negative lists!) |
| Search with early exit | `break` on the first hit, or `for ... else` for not-found |
| Factorial | `result = 1`, multiply by 2..n |
| Prime check | try divisors 2..√n; any divisor means not prime |
| Fibonacci | keep two values: `a, b = b, a + b` |
| Digits | `n % 10` is the last digit, `n //= 10` drops it |

> **Try it**

```python
import math

daily_sales = [120, -30, 250, 90, -10]

total = 0
for x in daily_sales:
    total += x

best = daily_sales[0]
for x in daily_sales[1:]:
    if x > best:
        best = x

negatives = 0
for x in daily_sales:
    if x < 0:
        negatives += 1

print(total, best, negatives, "| built-ins:", sum(daily_sales), max(daily_sales))

fact = 1
for k in range(2, 6):
    fact *= k
print("5! =", fact, math.factorial(5))

n = 91
is_prime = n > 1
for d in range(2, math.isqrt(n) + 1):  # isqrt = integer square root
    if n % d == 0:
        is_prime = False
        break
print(n, "prime?", is_prime)

a, b = 0, 1
fibs = []
for _ in range(10):  # _ = "I don't need this variable"
    fibs.append(a)
    a, b = b, a + b  # right side is evaluated before assigning
print(fibs)

num, digit_sum = 4096, 0
while num > 0:
    digit_sum += num % 10
    num //= 10
print("digit sum:", digit_sum)
print(any(x < 0 for x in daily_sales), all(x < 1000 for x in daily_sales))
```

<details><summary>Output</summary>

```text
420 250 2 | built-ins: 420 250
5! = 120 120
91 prime? False
[0, 1, 1, 2, 3, 5, 8, 13, 21, 34]
digit sum: 19
True True
```
</details>

Why only up to √n? If `n = a * b` and `a > √n`, then `b < √n`, so you'd
already have found `b`.

> **Practice**
>
> - `p06_palindrome_number.py`: reverse digits without strings (LeetCode 9)
> - `p07_fibonacci.py`: iterative Fibonacci (LeetCode 509)
> - `p08_count_primes.py`: prime checks, then a faster sieve (LeetCode 204)

---

## 11. Data structures

| | `list` | `tuple` | `set` | `dict` |
|---|---|---|---|---|
| Literal | `[1, 2]` | `(1, 2)` | `{1, 2}` | `{"k": 1}` |
| JS cousin | `Array` | — | `Set` | `Object` / `Map` |
| Ordered | yes | yes | no | yes (insertion order) |
| Mutable | yes | **no** | yes | yes |
| Duplicates | yes | yes | **no** | keys unique |
| `x in c` speed | O(n) scan | O(n) | **O(1)** | **O(1)** by key |
| Use for | ordered items you change | fixed records, dict keys | uniqueness, "seen it?", set maths | lookup by key, JSON-like records |

Gotchas: `{}` is an empty **dict**, so write `set()` for an empty set. A
one-item tuple needs a comma: `(5,)`.

### Lists

> **Try it**

```python
tasks = ["design", "build"]
tasks.append("test")  # add one item
tasks.insert(0, "plan")  # add at a position
tasks.extend(["deploy", "monitor"])  # add many
print(tasks)

tasks[1] = "design v2"  # replace by index
tasks.remove("monitor")  # remove first matching value
last = tasks.pop()  # remove + return last item
print(tasks, "| popped:", last)
print(tasks[-2:], "build" in tasks, tasks.index("build"), len(tasks))

nums = [5, 3, 9, 1]
print(sorted(nums), nums)  # sorted() returns a NEW list
nums.sort(reverse=True)  # .sort() sorts IN PLACE and returns None
print(nums)
print(sorted([10, 9, 100]))  # numeric sort - no JS-style "10" < "9"
```

<details><summary>Output</summary>

```text
['plan', 'design', 'build', 'test', 'deploy', 'monitor']
['plan', 'design v2', 'build', 'test'] | popped: deploy
['build', 'test'] True 2 4
[1, 3, 5, 9] [5, 3, 9, 1]
[9, 5, 3, 1]
[9, 10, 100]
```
</details>

Classic bug: `nums = nums.sort()` sets `nums` to `None`.

### References and copies

Assignment never copies. `b = a` gives two names for **one** list.

> **Try it**

```python
import copy

a = [1, 2, 3]
b = a  # same list
b.append(4)
print(a)

c = a.copy()  # shallow copy (also a[:] or list(a))
c.append(5)
print(a, c)

grid = [[0, 0], [0, 0]]
shallow = grid.copy()
deep = copy.deepcopy(grid)
shallow[0][0] = 9  # inner lists are still shared!
print(grid, deep)

bad = [[0] * 2] * 2  # two references to ONE inner list
bad[0][0] = 7
good = [[0] * 2 for _ in range(2)]  # a new inner list each time
good[0][0] = 7
print(bad, good)
```

<details><summary>Output</summary>

```text
[1, 2, 3, 4]
[1, 2, 3, 4] [1, 2, 3, 4, 5]
[[9, 0], [0, 0]] [[0, 0], [0, 0]]
[[7, 0], [7, 0]] [[7, 0], [0, 0]]
```
</details>

### Tuples and unpacking

A tuple is an immutable sequence, used for fixed records ("this row has a
name, a qty and a price") and as dict keys. Unpacking works like JS array
destructuring:

> **Try it**

```python
point = (12.97, 77.59)
lat, lon = point
row = ("SKU-1", "Mug", 3, 4.5)
sku, _, qty, price = row  # _ for values you don't need
first, *middle, last = [10, 20, 30, 40, 50]  # * collects the rest
print(lat, lon, sku, qty * price, first, middle, last)

distances = {("BOM", "DEL"): 1148, ("DEL", "BLR"): 1740}  # tuple keys
print(distances[("BOM", "DEL")])
```

<details><summary>Output</summary>

```text
12.97 77.59 SKU-1 13.5 10 [20, 30, 40] 50
1148
```
</details>

### Sets

> **Try it**

```python
web = {"u1", "u2", "u3", "u5"}
app = {"u2", "u3", "u4"}
print(sorted(web & app))  # in both (intersection)
print(sorted(web | app))  # in either (union)
print(sorted(web - app))  # web only (difference)
print(sorted(web ^ app))  # in exactly one (symmetric difference)

seen = set()
seen.add("u9")
seen.discard("nope")  # no error if missing (remove() would raise)
print("u9" in seen, len(seen))

emails = ["a@x.com", "b@x.com", "a@x.com"]
print(len(set(emails)), list(dict.fromkeys(emails)))  # dedupe; 2nd keeps order
```

<details><summary>Output</summary>

```text
['u2', 'u3']
['u1', 'u2', 'u3', 'u4', 'u5']
['u1', 'u5']
['u1', 'u4', 'u5']
True 1
2 ['a@x.com', 'b@x.com']
```
</details>

Sets are unordered: printing a set can show any order. That's why the snippet
sorts before printing.

### Dicts

> **Try it**

```python
user = {"id": 7, "name": "Meera", "plan": "free"}
print(user["name"], user.get("email"), user.get("email", "n/a"))

user["plan"] = "pro"  # update
user["email"] = "m@example.com"  # add
removed = user.pop("id")  # remove + return
print(user, removed)
print("plan" in user, list(user.keys()), list(user.values()))

for key, value in user.items():  # the most common way to loop
    print(f"{key:>5}: {value}")

merged = user | {"plan": "team", "seats": 5}  # new dict; right side wins
print(merged["plan"], merged["seats"], user["plan"])
```

<details><summary>Output</summary>

```text
Meera None n/a
{'name': 'Meera', 'plan': 'pro', 'email': 'm@example.com'} 7
True ['name', 'plan', 'email'] ['Meera', 'pro', 'm@example.com']
 name: Meera
 plan: pro
email: m@example.com
team 5 pro
```
</details>

`user["missing"]` raises `KeyError`. Use `.get()` when a key may be absent.

### Counting and grouping

These two patterns cover a huge share of real-world and interview code:

> **Try it**

```python
statuses = ["paid", "failed", "paid", "refunded", "paid"]
counts = {}
for s in statuses:
    counts[s] = counts.get(s, 0) + 1  # 0 the first time we see s
print(counts)

orders = [("north", 120), ("south", 80), ("north", 45)]
by_region = {}
for region, amount in orders:
    by_region.setdefault(region, []).append(amount)  # create list on first sight
print(by_region)

from collections import Counter, defaultdict  # the shortcuts

print(Counter(statuses).most_common(1))
groups = defaultdict(list)
for region, amount in orders:
    groups[region].append(amount)
print(dict(groups))
```

<details><summary>Output</summary>

```text
{'paid': 3, 'failed': 1, 'refunded': 1}
{'north': [120, 45], 'south': [80]}
[('paid', 3)]
{'north': [120, 45], 'south': [80]}
```
</details>

### Comprehensions

A compact `map` + `filter`:

```python
[expr for item in iterable if condition]  # list
{key: value for item in iterable}  # dict
{expr for item in iterable}  # set
(expr for item in iterable)  # generator: lazy, no list built
```

> **Try it**

```python
prices = [120, 45, 300, 15]
print([p * 2 for p in prices])
print([p for p in prices if p >= 100])
print(["high" if p >= 100 else "low" for p in prices])  # if/else goes BEFORE for

words = ["Apple", "banana", "apple", "Cherry"]
print(sorted({w.lower() for w in words}))  # sets are unordered, so sort to print
print({w: len(w) for w in words if w[0].isupper()})

matrix = [[1, 2], [3, 4], [5]]
print([n for row in matrix for n in row])  # flatten: read like nested loops
print(sum(p * 2 for p in prices))  # generator expression: no list built
```

<details><summary>Output</summary>

```text
[240, 90, 600, 30]
[120, 300]
['high', 'low', 'high', 'low']
['apple', 'banana', 'cherry']
{'Apple': 5, 'Cherry': 6}
[1, 2, 3, 4, 5]
960
```
</details>

If a comprehension needs nested `if/else` and two loops, write a normal loop.
Readability wins.

### Sorting with key=

`sorted(iterable, key=fn, reverse=False)` calls `fn` on each item and sorts
by the result. Python's sort is **stable**: equal keys keep their original
order.

> **Try it**

```python
products = [
    {"name": "Lamp", "category": "home", "price": 40},
    {"name": "Desk", "category": "home", "price": 220},
    {"name": "Pen", "category": "office", "price": 3},
    {"name": "Chair", "category": "office", "price": 150},
]
by_price = sorted(products, key=lambda p: p["price"], reverse=True)
print([p["name"] for p in by_price])

# multi-key: category A-Z, then price high-to-low (negate a number to flip it)
multi = sorted(products, key=lambda p: (p["category"], -p["price"]))
print([p["name"] for p in multi])

names = ["bob", "Alice", "carol"]
print(sorted(names), sorted(names, key=str.lower), sorted(names, key=len))

stock = {"apples": 12, "pears": 40, "plums": 7}
print(sorted(stock.items(), key=lambda kv: kv[1]))
print(max(stock, key=stock.get))  # key with the largest value
```

<details><summary>Output</summary>

```text
['Desk', 'Chair', 'Lamp', 'Pen']
['Desk', 'Lamp', 'Chair', 'Pen']
['Alice', 'bob', 'carol'] ['Alice', 'bob', 'carol'] ['bob', 'Alice', 'carol']
[('plums', 7), ('apples', 12), ('pears', 40)]
pears
```
</details>

### Nested data (the shape of API and LLM responses)

> **Try it**

```python
response = {
    "status": "ok",
    "data": {
        "customer": {"id": "C1", "name": "Ravi"},
        "orders": [
            {"id": "O1", "items": [{"sku": "A", "qty": 2, "price": 9.5}]},
            {"id": "O2", "items": [{"sku": "B", "qty": 1, "price": 30.0},
                                   {"sku": "C", "qty": 3, "price": 2.0}]},
        ],
    },
}
print(response["data"]["customer"]["name"])
print(response["data"]["orders"][1]["items"][-1]["sku"])
print(response.get("paging", {}).get("next", "no more pages"))  # safe access

for order in response["data"]["orders"]:
    total = sum(i["qty"] * i["price"] for i in order["items"])
    print(order["id"], total)

skus = [i["sku"] for o in response["data"]["orders"] for i in o["items"]]
print(skus)
```

<details><summary>Output</summary>

```text
Ravi
C
no more pages
O1 19.0
O2 36.0
['A', 'B', 'C']
```
</details>

### Choosing a structure

| Question | Use |
|----------|-----|
| Ordered items I'll add to, sort or change? | `list` |
| Fixed record, or a dict key made of several values? | `tuple` |
| "Have I seen this?", dedupe, overlap between groups? | `set` |
| Look something up by name or ID? Count or group? | `dict` |

Interview tip: if a brute-force answer has a nested loop, ask whether a `set`
or `dict` lookup can replace the inner loop. That's the jump from O(n²) to O(n).

> **Practice** (easy to medium, in this order)
>
> - `p09_valid_palindrome.py`: string cleaning and two pointers (LeetCode 125)
> - `p10_two_sum.py`: dict lookup instead of a nested loop (LeetCode 1)
> - `p11_contains_duplicate.py`: sets (LeetCode 217)
> - `p12_valid_anagram.py`: counting (LeetCode 242)
> - `p13_valid_parentheses.py`: a list as a stack (LeetCode 20)
> - `p14_best_time_to_buy_and_sell_stock.py`: running minimum (LeetCode 121)
> - `p15_group_anagrams.py`: grouping with tuple/str keys (LeetCode 49)
> - `p16_top_k_frequent_elements.py`: counting + sorting with `key` (LeetCode 347)

---

## 12. Functions, part 2: closures, generators, map/filter

### Functions are values

Like in JavaScript, you can pass functions around, return them, and store
them in lists and dicts. A dict of functions is a neat replacement for a
long `if/elif` chain:

> **Try it**

```python
def to_upper(s: str) -> str:
    return s.upper()


def to_snake(s: str) -> str:
    return s.strip().lower().replace(" ", "_")


formatters = {"upper": to_upper, "snake": to_snake}
print(formatters["snake"]("  Order Total "), formatters["upper"]("ok"))


def apply_twice(fn, value):
    return fn(fn(value))


print(apply_twice(lambda x: x * 3, 2))
```

<details><summary>Output</summary>

```text
order_total OK
18
```
</details>

### Closures and nonlocal

An inner function remembers variables from the function that created it
(same as JS closures). To **rebind** such a variable from inside, declare it
`nonlocal`:

> **Try it**

```python
def make_rate_limiter(max_calls: int):
    calls = 0

    def allow() -> bool:
        nonlocal calls  # without this, `calls += 1` raises UnboundLocalError
        if calls >= max_calls:
            return False
        calls += 1
        return True

    return allow


allow = make_rate_limiter(2)
print(allow(), allow(), allow())

other = make_rate_limiter(1)  # independent state
print(other(), allow())
```

<details><summary>Output</summary>

```text
True True False
True False
```
</details>

### map and filter vs comprehensions

`map(fn, items)` and `filter(fn, items)` return **lazy iterators**; wrap
them in `list()` to see the values. Most Python code prefers comprehensions
because they read more naturally:

```python
list(map(str.upper, names))  # same as [n.upper() for n in names]
list(filter(lambda n: n > 0, nums))  # same as [n for n in nums if n > 0]
```

### Generators

A function with `yield` returns a **generator**: it produces values one at
a time, on demand, and pauses in between (like JS `function*`). It's good for
large or endless streams, such as reading a huge file or streaming LLM tokens
on Day 4.

> **Try it**

```python
def countdown(n: int):
    while n > 0:
        yield n  # hand back a value and pause here
        n -= 1


gen = countdown(3)
print(next(gen), next(gen))  # pull values one at a time
print(list(countdown(5)))  # or consume them all


def batched(items: list, size: int):
    """Yield successive chunks - handy for API calls with a batch limit."""
    for start in range(0, len(items), size):
        yield items[start : start + size]


for batch in batched(list(range(7)), 3):
    print(batch)
```

<details><summary>Output</summary>

```text
3 2
[5, 4, 3, 2, 1]
[0, 1, 2]
[3, 4, 5]
[6]
```
</details>

> **Practice**
>
> - `p17_running_sum.py`: a list version and a generator version (LeetCode 1480)
> - `p18_order_total.py`: `*args`, keyword-only arguments and `**kwargs`
> - `p19_make_counter.py`: closures with `nonlocal`

---

## 13. Classes

Enough object-oriented Python to read and write the classes you'll meet in
SDKs, Pydantic models and agent frameworks.

| JavaScript | Python |
|------------|--------|
| `constructor(a) { this.a = a }` | `def __init__(self, a): self.a = a` |
| `this` (implicit) | `self` (explicit first parameter of every method) |
| `new Account()` | `Account()`: no `new` |
| `#private` | `_name` by convention ("internal, please don't touch") |
| `get total()` | `@property` |
| `class B extends A` / `super()` | `class B(A):` / `super().__init__(...)` |
| `toString()` | `__str__` / `__repr__` |

> **Try it**

```python
class Account:
    bank_name = "Demo Bank"  # class attribute, shared by all instances

    def __init__(self, owner: str, balance: float = 0.0):
        self.owner = owner  # instance attributes
        self._balance = balance  # leading _ = internal

    def deposit(self, amount: float) -> None:
        if amount <= 0:
            raise ValueError("amount must be positive")  # errors: Day 2
        self._balance += amount

    @property
    def balance(self) -> float:  # read like an attribute: acct.balance
        return self._balance

    def __repr__(self) -> str:  # how the object prints
        return f"Account({self.owner!r}, {self._balance:.2f})"


class SavingsAccount(Account):  # inheritance
    def __init__(self, owner: str, balance: float = 0.0, rate: float = 0.04):
        super().__init__(owner, balance)
        self.rate = rate

    def add_interest(self) -> None:
        self.deposit(round(self.balance * self.rate, 2))


acct = SavingsAccount("Farah", 1000)
acct.deposit(250)
acct.add_interest()
print(acct, acct.balance, acct.bank_name)
print(isinstance(acct, Account), type(acct).__name__)
```

<details><summary>Output</summary>

```text
Account('Farah', 1300.00) 1300.0 Demo Bank
True SavingsAccount
```
</details>

### Dunder ("double underscore") methods

These hook your class into Python's syntax:

| Method | Enables |
|--------|---------|
| `__init__` | `Thing(...)` |
| `__repr__` / `__str__` | `print(thing)`, debugging |
| `__eq__` | `a == b` |
| `__len__` | `len(thing)` |
| `__contains__` | `x in thing` |
| `__iter__` | `for x in thing` |
| `__lt__` | `a < b`, and therefore `sorted(things)` |

### Dataclasses

Most classes that mainly hold data should be **dataclasses**. You get
`__init__`, `__repr__` and `__eq__` written for you:

> **Try it**

```python
from dataclasses import dataclass, field


@dataclass
class Shipment:
    tracking_id: str
    weight_kg: float
    express: bool = False
    tags: list[str] = field(default_factory=list)  # safe mutable default

    @property
    def cost(self) -> float:
        base = 5 + 2.5 * self.weight_kg
        return round(base * (1.5 if self.express else 1), 2)


s1 = Shipment("TRK1", 4)
s2 = Shipment("TRK1", 4)
s3 = Shipment("TRK2", 1.2, express=True, tags=["fragile"])
print(s1)
print(s1 == s2, s3.cost, s3.tags)


@dataclass(frozen=True)  # immutable: assignment raises an error, and it's hashable
class Money:
    amount: int  # minor units (cents / paise)
    currency: str


print(Money(1999, "USD") == Money(1999, "USD"), {Money(1, "EUR")})
```

<details><summary>Output</summary>

```text
Shipment(tracking_id='TRK1', weight_kg=4, express=False, tags=[])
True 12.0 ['fragile']
True {Money(amount=1, currency='EUR')}
```
</details>

On Day 3 you'll meet **Pydantic** models. They look like dataclasses but also
validate and convert data, which is ideal for API and LLM payloads.

> **Practice**
>
> - `p20_min_stack.py`: a class with O(1) `get_min` (LeetCode 155)
> - `p21_shopping_cart.py`: a dataclass with `@property` and dunder methods
> - `p22_lru_cache.py`: a classic design problem (LeetCode 146). Stretch goal.

---

## 14. Day 1 checklist

You're ready for Day 2 if you can do these without looking anything up:

- [ ] Run a file and the REPL with uv; lint and format with ruff
- [ ] Explain `/` vs `//`, `==` vs `is`, and why `[]` is falsy
- [ ] Cast strings from input or files to numbers, and format numbers with f-strings
- [ ] Write a flat `if/elif` chain, a ternary and a `match` with a guard
- [ ] Use `enumerate`, `zip`, `break`, `continue` and loop-`else`
- [ ] Pick the right of list / tuple / set / dict, and explain why
- [ ] Count and group with a dict; write list and dict comprehensions
- [ ] Sort by multiple keys with `key=`
- [ ] Write functions with defaults, keyword-only args, `*args`, `**kwargs`
- [ ] Explain the mutable-default trap and LEGB scope (no block scope!)
- [ ] Write a closure with `nonlocal` and a generator with `yield`
- [ ] Write a class with `@property` and a dataclass
- [ ] All 22 practice files pass: `uv run pytest day1_python_core/practice`
