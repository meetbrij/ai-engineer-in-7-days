"""P19 - Make a Counter  [Easy]  - SOLUTION

Original problem (not from LeetCode).

Write make_counter(start=0, step=1) that returns TWO functions sharing
private state (a closure):

    next_value, reset = make_counter(10, step=5)
    next_value() -> 10
    next_value() -> 15
    next_value() -> 20
    reset()            # back to the start value; returns None
    next_value() -> 10

Each call to make_counter creates an independent counter.

Concepts: functions returning functions, closures, `nonlocal`.

Run the tests:
    uv run pytest day1_python_core/solutions/p19_make_counter.py
"""


def make_counter(start: int = 0, step: int = 1):
    current = start

    def next_value() -> int:
        nonlocal current  # we rebind `current`, so declare it nonlocal
        value = current
        current += step
        return value

    def reset() -> None:
        nonlocal current
        current = start

    return next_value, reset


# --- Tests: don't edit below this line ---------------------------------------


def test_counts_with_step():
    next_value, _ = make_counter(10, step=5)
    assert [next_value() for _ in range(3)] == [10, 15, 20]


def test_defaults():
    next_value, _ = make_counter()
    assert [next_value(), next_value(), next_value()] == [0, 1, 2]


def test_reset():
    next_value, reset = make_counter(3)
    next_value()
    next_value()
    assert reset() is None
    assert next_value() == 3


def test_counters_are_independent():
    a, _ = make_counter()
    b, _ = make_counter(100)
    a()
    a()
    assert b() == 100
    assert a() == 2
