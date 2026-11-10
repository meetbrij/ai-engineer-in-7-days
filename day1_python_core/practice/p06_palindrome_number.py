"""P06 - Palindrome Number  [Easy]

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
    uv run pytest day1_python_core/practice/p06_palindrome_number.py
"""

import math


def is_palindrome(x: int) -> bool:
    # Write your solution here (no str() allowed!).
    if x < 0:
        return False
    original = x
    reversed = 0
    while x > 0:
        last_digit = x % 10  # last digit
        reversed = reversed * 10
        print("reversed multiple: ", reversed)
        reversed = reversed + last_digit  # append last digit
        print("reversed.        : ", reversed)
        x //= 10  # drop last digit
        print("original: ", original, "x: ", x)
    return reversed == original


def is_palindrome_v2(x: int) -> bool:
    check_palindrame = False
    num = x

    # Step 1: Find the place value of the highest digit (e.g., 1000000 for a 7-digit number)
    highest_place = 1
    while highest_place <= num // 10:
        highest_place *= 10

    # alternatively calculating using 10 to the power of len
    highest_place = 10 ** (len(str(num)) - 1)

    # Calculate highest place value mathematically
    highest_place = 10 ** int(math.log10(num))

    # print(f"log10: {math.log10(num)} vs len: {len(str(num))} ")
    print(f"highest_place for {x} is {highest_place}")
    # Step 2: Loop to extract pairs moving inside
    while num > 0:
        # Extract the outermost digits
        first_digit = num // highest_place
        # print(f"{num // highest_place} vs {num / highest_place}")
        last_digit = num % 10

        print(f"First: {first_digit}, Last: {last_digit}")
        check_palindrame = first_digit == last_digit

        # If only 1 digit is left, break to avoid double-processing
        if highest_place == 1 or not check_palindrame:
            break

        # Step 3: Strip the first and last digits from the number
        print(
            f"num mod hp {num % highest_place} div by 10 {(num % highest_place) // 10}"
        )
        num = (num % highest_place) // 10

        # Reduce the place value by 2 digits (since we removed one from each end)
        highest_place //= 100
        # print(f"trimmed num {num} and highest_place {highest_place}")

    print("check_palindrame: ", check_palindrame)
    return check_palindrame


def is_palindrome_v3(x: int) -> bool:
    num_str = str(x)
    reverse_num_str = num_str[::-1]
    print(f"{num_str} : {reverse_num_str}")
    return num_str == reverse_num_str


is_palindrome_v2(1234321)
is_palindrome_v2(23441325325235)

# learnings
# for finding the last digit use modulor: num % 10
# for dropping the last digit use division: num //= 10
# for extracting the first digit use division: num //=  10^num_length-1
# for extracting the first digit use division: num //=  10^math.log10(num)
# for trimming num from both sides: num = (num % highest_place) // 10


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


def test_some_more():
    assert is_palindrome(12) is False
    assert is_palindrome(74) is False
    assert is_palindrome(1221) is True
    assert is_palindrome(123321) is True
    assert is_palindrome(23421321321321232442) is False
