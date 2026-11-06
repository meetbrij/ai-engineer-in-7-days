"""P15 - Group Anagrams  [Medium]  - SOLUTION

Based on LeetCode 49: https://leetcode.com/problems/group-anagrams/

Group the words that are anagrams of each other. Groups and the words
inside them can be in any order.

Example:
    group_anagrams(["eat", "tea", "tan", "ate", "nat", "bat"])
        -> [["eat", "tea", "ate"], ["tan", "nat"], ["bat"]]

Hint: anagrams share the same sorted letters, so "".join(sorted(word)) makes
a perfect dict key. Group with setdefault or defaultdict(list).

Concepts: grouping pattern, sorted() on a string, dict.values().

Run the tests:
    uv run pytest day1_python_core/solutions/p15_group_anagrams.py
"""

from collections import defaultdict


def group_anagrams(words: list[str]) -> list[list[str]]:
    groups = defaultdict(list)
    for word in words:
        key = "".join(sorted(word))  # "eat", "tea", "ate" -> "aet"
        groups[key].append(word)
    return list(groups.values())


# --- Tests: don't edit below this line ---------------------------------------


def normalise(groups):
    """Order doesn't matter, so sort inside and across groups before comparing."""
    return sorted(sorted(g) for g in groups)


def test_example():
    result = group_anagrams(["eat", "tea", "tan", "ate", "nat", "bat"])
    assert normalise(result) == [["ate", "eat", "tea"], ["bat"], ["nat", "tan"]]


def test_edges():
    assert normalise(group_anagrams([""])) == [[""]]
    assert normalise(group_anagrams(["a"])) == [["a"]]
    assert normalise(group_anagrams(["ab", "ba", "abc"])) == [["ab", "ba"], ["abc"]]
