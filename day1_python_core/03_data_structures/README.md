# Day 1 · Topic 3 — Data Structures

**Exercises in this folder**

| File | Covers |
|------|--------|
| `ex01_strings.py` | indexing, slicing, immutability, common methods, split/join, searching, validation, cleaning messy text |
| `ex02_lists_and_tuples.py` | lists (CRUD, slicing, copying, sorting), tuples, unpacking, mutability traps |
| `ex03_sets_and_dicts.py` | sets and set algebra, dicts (CRUD, iteration, `get`, `setdefault`), counting and grouping |
| `ex04_comprehensions_sorting_nested.py` | list/dict/set comprehensions, generator expressions, `sorted` with `key`, nested structures shaped like API JSON, choosing a structure |

---

## Sequences: indexing and slicing

Strings, lists and tuples are **sequences** — ordered, indexed from 0.

```text
 s = "PORTFOLIO"
       P  O  R  T  F  O  L  I  O
index  0  1  2  3  4  5  6  7  8
neg   -9 -8 -7 -6 -5 -4 -3 -2 -1
```

- `s[0]` → `"P"`, `s[-1]` → `"O"` (last).
- Slice `s[start:stop:step]`, stop **exclusive**: `s[0:4]` → `"PORT"`,
  `s[4:]` → `"FOLIO"`, `s[::-1]` → reversed, `s[::2]` → every 2nd.
- Slicing never raises `IndexError`; indexing out of range does.

## Strings

Immutable sequences of Unicode characters. Every method returns a **new**
string; the original is untouched.

| Need | Method |
|------|--------|
| Clean whitespace | `strip()`, `lstrip()`, `rstrip()` |
| Case | `lower()`, `upper()`, `title()`, `casefold()` (for comparisons) |
| Search | `in`, `find()` (−1 if missing), `index()` (raises), `count()`, `startswith()`, `endswith()` |
| Replace | `replace(old, new)`, `removeprefix()`, `removesuffix()` |
| Split / join | `split(sep)`, `"sep".join(items)`, `splitlines()` |
| Validate | `isdigit()`, `isalpha()`, `isalnum()`, `isspace()` |
| Pad | `zfill()`, `ljust()`, `rjust()`, `center()` (or f-string specs) |

Building a string in a loop with `+=` is fine for small cases; for many
pieces, collect them in a list and `"".join(parts)`.

## The four core containers

| | list | tuple | set | dict |
|---|---|---|---|---|
| Literal | `[1, 2]` | `(1, 2)` | `{1, 2}` | `{"a": 1}` |
| Ordered | yes | yes | no | yes (insertion order, 3.7+) |
| Mutable | yes | **no** | yes | yes |
| Duplicates | allowed | allowed | **no** | keys unique |
| Lookup `x in c` | O(n) — scans | O(n) | **O(1)** | **O(1)** by key |
| Typical use | ordered collection you change | fixed record, dict key | uniqueness, membership, set maths | lookup by key, records, JSON |

Empty set is `set()` — `{}` is an empty **dict**. One-element tuple needs a
comma: `(5,)`.

### Mutability and references

Assignment never copies. `b = a` makes two names for **one** list; changing
`b` changes `a`. Copy explicitly:

```python
b = a.copy()  # shallow copy (or a[:], list(a))
import copy

c = copy.deepcopy(nested)  # copies inner lists/dicts too
```

Only **immutable** (hashable) values can be set members or dict keys:
`str`, `int`, `float`, `tuple` of immutables — not lists or dicts.

### Dict essentials

```python
client = {"id": "C01", "name": "Asha", "aum": 4_250_000}
client["name"]  # KeyError if missing
client.get("rm", "unassigned")  # default instead of error
client["risk"] = "moderate"  # add / update
for key, value in client.items():  # iterate pairs
    ...
```

`collections.Counter` and `collections.defaultdict` (Day 2) make counting
and grouping even shorter — you'll write them by hand first.

## Comprehensions

A compact way to build a collection from another:

```python
[expr for item in iterable if condition]  # list
{key: value for item in iterable}  # dict
{expr for item in iterable}  # set
(expr for item in iterable)  # generator - lazy, no list built
```

Use them for simple map/filter shapes. If it needs nested `if/else` and two
loops, write a normal loop — readability wins.

## Sorting

- `sorted(iterable)` returns a **new** list; `list.sort()` sorts **in place**
  and returns `None`.
- `key=` takes a function that maps each item to the value to sort by:
  `sorted(trades, key=lambda t: t["value"], reverse=True)`.
- Sort is **stable** — equal keys keep their original order, so you can sort
  by secondary key first, then primary. Or use a tuple key:
  `key=lambda t: (t["region"], -t["value"])`.

(`lambda` is a tiny anonymous function — formally covered in Topic 4.)

## Nested structures

Real data — API responses, LLM structured output, config — is lists of dicts
of lists. Read it from the outside in:

```python
response["data"]["orders"][0]["items"][-1]["sku"]
```

Use `.get()` for keys that might be missing; you'll formalise this with
Pydantic on Day 3.

## Choosing the right structure

| Question | Use |
|----------|-----|
| Ordered items I'll append/sort/change? | list |
| Fixed group of values / record / dict key? | tuple |
| "Have I seen this?" / remove duplicates / overlaps between groups? | set |
| Look up a value by a name or ID? | dict |
| Count or group items? | dict (then `Counter` / `defaultdict`) |

---

## Self-check questions

1. What's the difference between `s.find("x")` and `s.index("x")`?
2. Why is `x in my_set` faster than `x in my_list` for large collections?
3. After `b = a; b.append(1)`, what is `a`? How do you avoid that?
4. Why can't a list be a dict key, but a tuple can?
5. What does `list.sort()` return?
