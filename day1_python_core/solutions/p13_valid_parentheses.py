"""P13 - Valid Parentheses  [Easy]  - SOLUTION

Based on LeetCode 20: https://leetcode.com/problems/valid-parentheses/

Given a string of only ()[]{} characters, return True if every opener is
closed by the same type, in the right order.

Examples:
    is_valid("()[]{}") -> True
    is_valid("(]")     -> False
    is_valid("([)]")   -> False
    is_valid("{[]}")   -> True

Hint: use a list as a stack (append to push, pop() to pop) and a dict that
maps each closer to its opener.

Concepts: list as a stack, dict lookup, early return.

Run the tests:
    uv run pytest day1_python_core/solutions/p13_valid_parentheses.py
"""


def is_valid(s: str) -> bool:
    pairs = {")": "(", "]": "[", "}": "{"}
    stack = []
    for ch in s:
        if ch in pairs:  # a closer
            if not stack or stack.pop() != pairs[ch]:
                return False
        else:  # an opener
            stack.append(ch)
    return not stack  # leftovers mean unclosed openers


# --- Tests: don't edit below this line ---------------------------------------


def test_examples():
    assert is_valid("()") is True
    assert is_valid("()[]{}") is True
    assert is_valid("(]") is False
    assert is_valid("([)]") is False
    assert is_valid("{[]}") is True


def test_edges():
    assert is_valid("") is True
    assert is_valid("(") is False
    assert is_valid(")") is False
    assert is_valid("((((((()))))))") is True
