"""P02 - Format a Duration  [Easy]  - SOLUTION

Original problem (not from LeetCode).

A video platform stores watch time in whole seconds. Return it as
"<h>h <mm>m <ss>s", where minutes and seconds are always two digits and
hours can be any size.

Examples:
    format_duration(9754) -> "2h 42m 34s"
    format_duration(65)   -> "0h 01m 05s"
    format_duration(90000) -> "25h 00m 00s"

Concepts: // and %, f-string zero padding ({n:02d}).

Run the tests:
    uv run pytest day1_python_core/solutions/p02_format_duration.py
"""


def format_duration(seconds: int) -> str:
    # divmod gives (quotient, remainder) in one step.
    hours, rest = divmod(seconds, 3600)
    minutes, secs = divmod(rest, 60)
    return f"{hours}h {minutes:02d}m {secs:02d}s"


# --- Tests: don't edit below this line ---------------------------------------


def test_examples():
    assert format_duration(9754) == "2h 42m 34s"
    assert format_duration(65) == "0h 01m 05s"
    assert format_duration(90000) == "25h 00m 00s"


def test_boundaries():
    assert format_duration(0) == "0h 00m 00s"
    assert format_duration(59) == "0h 00m 59s"
    assert format_duration(60) == "0h 01m 00s"
    assert format_duration(3599) == "0h 59m 59s"
    assert format_duration(3600) == "1h 00m 00s"
