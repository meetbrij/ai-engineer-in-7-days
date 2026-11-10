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

import re


def is_valid_palindrome(s: str) -> bool:
    # Write your solution here.

    compare_s = re.sub(r"[ .,'\-:?]", "", s.lower())

    reverse_s = s[::-1].lower()
    reverse_s = re.sub(r"[ .,'\-:?]", "", reverse_s)
    print(f"{compare_s} == {reverse_s}")
    return compare_s == reverse_s


def is_valid_palindrome_v2(s: str) -> bool:
    cleaned = "".join(ch.lower() for ch in s if ch.isalnum())
    return cleaned == cleaned[::-1]


def is_valid_palindrome_two_pointers(s: str) -> bool:
    """Same result with O(1) extra memory."""
    i, j = 0, len(s) - 1
    while i < j:
        if not s[i].isalnum():
            i += 1
        elif not s[j].isalnum():
            j -= 1
        elif s[i].lower() != s[j].lower():
            return False
        else:
            i, j = i + 1, j - 1
    return True


is_valid_palindrome("0P")
is_valid_palindrome("No 'x' in 1-2-1 Nixon")
is_valid_palindrome("Was it a car or a cat I saw?")


# --- Tests: don't edit below this line ---------------------------------------


def test_examples():
    assert is_valid_palindrome("A man, a plan, a canal: Panama") is True
    assert is_valid_palindrome("race a car") is False
    assert is_valid_palindrome(" ") is True


def test_digits_count():
    assert is_valid_palindrome("0P") is False
    assert is_valid_palindrome("No 'x' in 1-2-1 Nixon") is True
    assert is_valid_palindrome("Was it a car or a cat I saw?") is True
