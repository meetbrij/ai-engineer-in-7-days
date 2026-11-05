# Day 1 · Topic 1 — Basics

**Exercises in this folder**

| File | Covers |
|------|--------|
| `ex01_variables_and_data_types.py` | variables, naming, `int` `float` `str` `bool` `None`, `type()`, dynamic typing |
| `ex02_type_casting_and_operators.py` | casting, arithmetic / comparison / logical / assignment / membership / identity operators, precedence |
| `ex03_input_fstrings_comments_pep8.py` | `input()`, f-strings and format specs, comments, docstrings, PEP 8 |

---

## Part A — Setting up your machine

### Why uv

**uv** (by Astral) is one tool for installing Python, creating the virtual
environment, adding packages and locking versions. It's fast and is the
default for new Python projects, so it's all we use here.

| Job | Command |
|-----|---------|
| Install Python | `uv python install 3.13` |
| Create a new project | `uv init my-project` |
| Add a package | `uv add httpx` (updates `pyproject.toml` and `uv.lock`) |
| Add a dev-only package | `uv add --dev pytest` |
| Install everything from the lockfile | `uv sync` |
| Run a script inside the environment | `uv run app.py` |
| Run a one-off tool | `uvx ruff check .` |

### Step 1 — Install uv

macOS / Linux:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
# or, with Homebrew:
brew install uv
```

Windows (PowerShell):

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

Check: `uv --version`

### Step 2 — Install Python through uv

```bash
uv python install 3.13
uv python list          # shows installed and available versions
```

You don't need the python.org installer. macOS ships an old system Python;
leave it alone and let uv manage project Pythons.

### Step 3 — VS Code

1. Install [VS Code](https://code.visualstudio.com/).
2. Copy the editor settings into place (once):
   `mkdir -p .vscode && cp vscode-settings/*.json .vscode/`
3. Open this repo folder. VS Code will offer the recommended extensions from
   `.vscode/extensions.json`: **Python**, **Pylance** and **Ruff**. Install them.
4. After `uv sync`, press `Cmd+Shift+P` → *Python: Select Interpreter* →
   choose `./.venv/bin/python`.
5. `.vscode/settings.json` turns on format-on-save with ruff.

### Step 4 — Create the environment for this repo

```bash
cd ai-engineer-in-7-days
uv sync               # reads pyproject.toml, creates .venv, installs ruff + pytest
uv run python --version
```

### What is a virtual environment?

A virtual environment (`.venv/`) is a private folder holding one Python
interpreter plus the packages for **one** project. Think of it like separate
trading books in a bank: positions in one book don't leak into another.
Project A can use `pandas 2.2` while project B uses `pandas 1.5`, with no
conflict. Never commit `.venv/` — it's rebuilt from `pyproject.toml` +
`uv.lock` with `uv sync`.

### The files uv manages

- `pyproject.toml` — what you *want*: project name, Python version range,
  dependencies, tool settings (ruff, pytest). Human-edited (or via `uv add`).
- `uv.lock` — what you *got*: exact versions of every package, so every
  machine installs the same thing. Commit it. Don't hand-edit it.
- `.python-version` — which Python uv uses for this folder.

### Running Python

```bash
uv run path/to/script.py      # run a file (most common)
uv run python                 # interactive REPL; exit() or Ctrl+D to quit
uv run python -c "print(2**10)"
```

The REPL is handy for trying one-liners. Real work goes in `.py` files.

---

## Part B — Language basics

### How Python runs your code

Python is **interpreted** and **dynamically typed**. The interpreter reads
your file top to bottom and executes each statement. You don't declare
types; each *value* has a type, and a variable is just a name pointing at a
value.

```python
amount = 100  # name 'amount' -> int object 100
amount = "100"  # same name now -> str object "100"
```

### Variables and naming

- Letters, digits, underscore; cannot start with a digit; case-sensitive.
- `snake_case` for variables and functions, `UPPER_CASE` for constants,
  `PascalCase` for classes.
- Avoid shadowing built-ins: don't name things `list`, `str`, `type`, `id`,
  `sum`, `input`.
- Python has no real constants; `MAX_RETRIES = 3` is a convention meaning
  "don't change this".

### Core data types

| Type | Example | Notes |
|------|---------|-------|
| `int` | `42`, `-7`, `1_000_000` | Unlimited size. Underscores aid readability. |
| `float` | `3.14`, `1e-3` | 64-bit binary floating point → `0.1 + 0.2 != 0.3` |
| `str` | `"hello"`, `'hi'`, `"""multi"""` | Immutable text (Unicode) |
| `bool` | `True`, `False` | Subclass of `int` (`True == 1`) |
| `NoneType` | `None` | "No value". Check with `is None`. |
| `complex` | `2 + 3j` | Rare outside science |

Containers (`list`, `tuple`, `dict`, `set`) come in Topic 3.

**Money and floats.** Floats can't represent most decimals exactly. For
currency, use `decimal.Decimal` or store integer minor units (paise /
cents). You'll see this in ex02.

### Mutability (preview)

`int`, `float`, `str`, `bool`, `tuple` are **immutable** — "changing" one
creates a new object. `list`, `dict`, `set` are **mutable**. This matters a
lot in Topics 3 and 4.

### Type casting (conversion)

| Call | Result | Fails on |
|------|--------|----------|
| `int("42")` | `42` | `int("4.2")`, `int("abc")` → `ValueError` |
| `int(4.9)` | `4` | truncates toward zero, doesn't round |
| `float("4.2")` | `4.2` | `float("abc")` |
| `str(42)` | `"42"` | never |
| `bool(x)` | `True`/`False` | never — see truthiness |
| `round(2.675, 2)` | `2.67` (!) | float can't store 2.675 exactly |
| `round(2.5)` | `2` (!) | rounds half to even ("banker's rounding") |

**Truthiness:** `0`, `0.0`, `""`, `None`, `[]`, `{}`, `set()` are falsy;
almost everything else is truthy. So `bool("False")` is `True`.

### Operators

| Kind | Operators |
|------|-----------|
| Arithmetic | `+ - * /` (always float), `//` (floor division), `%` (remainder), `**` (power) |
| Comparison | `== != < <= > >=` — chainable: `0 < x < 10` |
| Logical | `and or not` — short-circuit, return one of the operands |
| Assignment | `= += -= *= /= //= %= **=` and walrus `:=` |
| Membership | `in`, `not in` |
| Identity | `is`, `is not` — same object, not equal value. Use only for `None`. |

**Precedence (high → low):** `**` → unary `-` → `* / // %` → `+ -` →
comparisons → `not` → `and` → `or`. When in doubt, add parentheses.

### User input

`input("prompt")` always returns a `str`. Convert it yourself and expect
bad input (proper validation with `try/except` comes on Day 2).

### f-strings

```python
f"{name}"  # insert a value
f"{price:.2f}"  # 2 decimals
f"{amount:,.2f}"  # thousands separator
f"{ratio:.1%}"  # percentage
f"{code:>8}"  # right-align in 8 chars (< left, ^ centre)
f"{n:08d}"  # zero-pad
f"{value=}"  # debug: prints value=42
```

Format spec shape: `{value:[fill][align][width][,][.precision][type]}`.

### Comments and docstrings

- `#` comments explain **why**, not what. `x += 1  # increment x` is noise.
- Docstrings (`"""..."""`) as the first line of a module, function or class
  document **what it does**; tools and `help()` read them.
- Delete commented-out code; Git remembers it.

### PEP 8 — the style guide

PEP 8 is Python's official style guide. Key rules:

- 4 spaces per indent, never tabs.
- Line length: PEP 8 says 79; most teams use 88 (ruff/black default) — so do we.
- Spaces around operators and after commas: `total = a + b`, `f(a, b)`.
- No spaces inside brackets: `items[0]`, not `items[ 0 ]`.
- Two blank lines between top-level functions/classes, one between methods.
- Imports at the top, grouped: standard library, third-party, local.
- Naming as described above.

You don't memorise PEP 8 — you let **ruff** enforce it:

```bash
uv run ruff check .          # report problems
uv run ruff check . --fix    # auto-fix what it can
uv run ruff format .         # reformat code (like black)
```

The rules ruff checks are configured in `pyproject.toml` under `[tool.ruff]`.

---

## Self-check questions

1. Why should `.venv/` never be committed, but `uv.lock` should?
2. What does `7 // 2` give? `-7 // 2`? `7 % 3`?
3. Why is `bool("0")` `True`?
4. When is `is` the right operator?
5. Why might `0.1 + 0.2 == 0.3` be `False`, and what would you use for money?
