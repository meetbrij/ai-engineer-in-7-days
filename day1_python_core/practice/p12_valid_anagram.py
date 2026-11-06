"""P12 - Valid Anagram  [Easy]

Based on LeetCode 242: https://leetcode.com/problems/valid-anagram/

Return True if t is an anagram of s: same letters, same counts, any order.

Examples:
    is_anagram("anagram", "nagaram") -> True
    is_anagram("rat", "car")         -> False

Solve it by counting characters in a dict (counts[ch] = counts.get(ch, 0) + 1).
Then compare with the one-liners sorted(s) == sorted(t) and
collections.Counter(s) == Counter(t).

Concepts: dict counting pattern.

Run the tests:
    uv run pytest day1_python_core/practice/p12_valid_anagram.py
"""


def is_anagram(s: str, t: str) -> bool:
    # Write your solution here.
    raise NotImplementedError


# --- Tests: don't edit below this line ---------------------------------------


def test_examples():
    assert is_anagram("anagram", "nagaram") is True
    assert is_anagram("rat", "car") is False


def test_counts_matter():
    assert is_anagram("aacc", "ccac") is False
    assert is_anagram("listen", "silent") is True
    assert is_anagram("a", "ab") is False
    assert is_anagram("", "") is True
