"""P06 - Palindrome Number  [Easy]  - SOLUTION

Based on LeetCode 9: https://leetcode.com/problems/palindrome-number/

Return True if the integer x reads the same backwards as forwards.
Negative numbers are never palindromes (-121 reversed is "121-").

Do it WITHOUT converting to a string: peel digits off with % 10 and // 10.

Examples:
    is_palindrome(121)  -> True
    is_palindrome(-121) -> False
    is_palindrome(10)   -> False

Concepts: while loops, // and %, building a number digit by digit.

Run the tests:
    uv run pytest day1_python_core/solutions/p06_palindrome_number.py
"""


def is_palindrome(x: int) -> bool:
    if x < 0:
        return False
    original, reversed_num = x, 0
    while x > 0:
        reversed_num = reversed_num * 10 + x % 10  # append last digit
        x //= 10  # drop last digit
    return reversed_num == original


# --- Tests: don't edit below this line ---------------------------------------


def test_examples():
    assert is_palindrome(121) is True
    assert is_palindrome(-121) is False
    assert is_palindrome(10) is False


def test_more():
    assert is_palindrome(0) is True
    assert is_palindrome(7) is True
    assert is_palindrome(12321) is True
    assert is_palindrome(123321) is True
    assert is_palindrome(1000021) is False
