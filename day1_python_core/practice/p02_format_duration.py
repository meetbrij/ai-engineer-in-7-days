"""P02 - Format a Duration  [Easy]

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
    uv run pytest day1_python_core/practice/p02_format_duration.py
"""


def format_duration(seconds: int) -> str:
    hours = seconds // 60 // 60
    mins = seconds // 60 % 60
    secs = seconds % 60
    print(f"{hours}h {mins}m {secs}s")
    return f"{hours}h {mins:02d}m {secs:02d}s"


def format_duration_divmod(seconds: int) -> str:
    # divmod gives (quotient, remainder) in one step.
    hours, remainder = divmod(seconds, 3600)
    print(f"{hours} hours {remainder} remainder")
    minutes, secs = divmod(remainder, 60)
    print(f"{minutes} mins {secs} secs")
    return f"{hours}h {minutes:02d}m {secs:02d}s"


# format_duration(9754)
# format_duration(65)
# format_duration(0)
# format_duration(59)
# format_duration(60)
# format_duration(3599)
# format_duration(3600)
# format_duration(4000)
# format_duration(90000)
format_duration_divmod(9754)


def calculate_seconds(time: int) -> int:
    secs = time * 60 * 60  # if time > 1 else time * 60
    print(f"{time} hours is {secs} seconds")
    return secs


# calculate_seconds(0.1) #this one is incorrect
# calculate_seconds(1)
# calculate_seconds(5)
# calculate_seconds(25)
# calculate_seconds(24)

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
