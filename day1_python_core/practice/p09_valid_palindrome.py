"""P09 - Valid Palindrome  [Easy]

Based on LeetCode 125: https://leetcode.com/problems/valid-palindrome/

A phrase is a palindrome if, after lower-casing it and removing every
character that isn't a letter or digit, it reads the same both ways.

Examples:
    is_valid_palindrome("A man, a plan, a canal: Panama") -> True
    is_valid_palindrome("race a car") -> False
    is_valid_palindrome(" ") -> True   (empty after cleaning)

Bonus: solve it a second way with two pointers (i from the left, j from the
right) without building a cleaned string.

Concepts: str methods (isalnum, lower), comprehensions, slicing [::-1].

Run the tests:
    uv run pytest day1_python_core/practice/p09_valid_palindrome.py
"""


def is_valid_palindrome(s: str) -> bool:
    # Write your solution here.
    raise NotImplementedError


# --- Tests: don't edit below this line ---------------------------------------


def test_examples():
    assert is_valid_palindrome("A man, a plan, a canal: Panama") is True
    assert is_valid_palindrome("race a car") is False
    assert is_valid_palindrome(" ") is True


def test_digits_count():
    assert is_valid_palindrome("0P") is False
    assert is_valid_palindrome("No 'x' in 1-2-1 Nixon") is True
    assert is_valid_palindrome("Was it a car or a cat I saw?") is True
