"""P20 - Min Stack  [Medium]

Based on LeetCode 155: https://leetcode.com/problems/min-stack/

Design a stack that supports push, pop, top and get_min, ALL in O(1) time.
(LeetCode uses camelCase getMin; Python style is snake_case.)

    s = MinStack()
    s.push(-2); s.push(0); s.push(-3)
    s.get_min() -> -3
    s.pop()
    s.top()     -> 0
    s.get_min() -> -2

pop, top and get_min are only called on a non-empty stack.

Hint: alongside each value, store the minimum *at that point*.
Pushing (value, current_min) tuples onto one list works nicely.

Concepts: classes, __init__, self, methods, tuples.

Run the tests:
    uv run pytest day1_python_core/practice/p20_min_stack.py
"""


class MinStack:
    def __init__(self) -> None:
        # store a tuple in a list with 2 values
        # 0th is the actual value pushed or appended
        # 1th is the min value cached
        # You are storing a pair of data as a tuple:
        # (the actual value, the min value in the stack at that exact moment).
        self._items: list[tuple[int, int]] = []  # (value, min so far)

    # A standard stack doesn't know what its minimum value is
    # without looking through every element (which is slow).
    def push(self, val: int) -> None:
        # first calcuate the minimum value between current min and val
        current_min = min(val, self._items[-1][1]) if self._items else val

        # binds the minimum "snapshot" directly to the val you are appending
        self._items.append((val, current_min))

    # When you pop items later, the stack automatically "remembers"
    # the old minimum perfectly without recalculating anything.
    def pop(self) -> None:
        self._items.pop()

    def top(self) -> int:
        # get the top most value in the stack
        # at 0th index
        return self._items[-1][0]

    def get_min(self) -> int:
        # gets the minimum value at O(1)
        # since the minimum is stored with the top
        # no need to calculate the min every time
        return self._items[-1][1]


# --- Tests: don't edit below this line ---------------------------------------


def test_leetcode_example():
    s = MinStack()
    s.push(-2)
    s.push(0)
    s.push(-3)
    assert s.get_min() == -3
    s.pop()
    assert s.top() == 0
    assert s.get_min() == -2


def test_duplicates_of_the_minimum():
    s = MinStack()
    for v in [5, 1, 1, 3]:
        s.push(v)
    s.pop()  # removes 3
    s.pop()  # removes one 1
    assert s.get_min() == 1
    s.pop()  # removes the other 1
    assert s.get_min() == 5


def test_two_stacks_dont_share_state():
    a, b = MinStack(), MinStack()
    a.push(1)
    b.push(9)
    assert (a.top(), b.top()) == (1, 9)
