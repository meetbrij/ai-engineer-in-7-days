"""P05 - HTTP Status Category  [Easy]

Original problem (not from LeetCode).

You'll call lots of APIs from Day 3. Write a function that turns an
HTTP status code into a short label. Use match/case.

    200                  -> "ok"
    201                  -> "created"
    204                  -> "no content"
    301, 302, 307, 308   -> "redirect"
    400, 422             -> "bad request"
    401, 403             -> "auth error"
    404                  -> "not found"
    429                  -> "rate limited"
    any other 400-499    -> "client error"
    any other 500-599    -> "server error"
    anything else        -> "unknown"

Concepts: match/case, | patterns, guards (case c if ...), wildcard _.

Run the tests:
    uv run pytest day1_python_core/practice/p05_http_status_category.py
"""

import pytest


def http_status_category(code: int) -> str:
    match code:
        case 200:
            return "ok"
        case 201:
            return "created"
        case 204:
            return "no content"
        case 301 | 302 | 307 | 308:  # either value
            return "redirect"
        case 400 | 422:  # either value
            return "bad request"
        case 401 | 403:  # either value
            return "auth error"
        case 404:
            return "not found"
        case 429:
            return "rate limited"
        case n if 400 <= n <= 499:  # type pattern + guard
            return "client error"
        case n if 500 <= n <= 599:
            return "server error"
        case _:
            return "unknown"


# --- Tests: don't edit below this line ---------------------------------------


@pytest.mark.parametrize(
    ("code", "expected"),
    [
        (200, "ok"),
        (201, "created"),
        (204, "no content"),
        (302, "redirect"),
        (308, "redirect"),
        (400, "bad request"),
        (422, "bad request"),
        (401, "auth error"),
        (403, "auth error"),
        (404, "not found"),
        (429, "rate limited"),
        (418, "client error"),
        (500, "server error"),
        (503, "server error"),
        (100, "unknown"),
        (600, "unknown"),
    ],
)
def test_categories(code, expected):
    assert http_status_category(code) == expected
