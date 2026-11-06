"""P22 - LRU Cache  [Medium (stretch)]  - SOLUTION

Based on LeetCode 146: https://leetcode.com/problems/lru-cache/

Design a Least Recently Used cache with a fixed capacity:

- get(key) returns the value, or -1 if missing. A hit makes that key the
  MOST recently used.
- put(key, value) inserts or updates the key and makes it most recently
  used. If that pushes the size over capacity, evict the LEAST recently
  used key.

Both must run in O(1) average time.

Hint: a plain dict remembers insertion order. To mark a key as recent,
pop it and insert it again; the least recent key is then the first one,
`next(iter(self.data))`. (collections.OrderedDict with move_to_end and
popitem(last=False) is the other classic answer.)

    cache = LRUCache(2)
    cache.put(1, 1); cache.put(2, 2)
    cache.get(1)    -> 1        # 1 is now most recent
    cache.put(3, 3)             # evicts key 2
    cache.get(2)    -> -1

Concepts: class design, dict ordering, thinking about time complexity.

Run the tests:
    uv run pytest day1_python_core/solutions/p22_lru_cache.py
"""


class LRUCache:
    def __init__(self, capacity: int) -> None:
        self.capacity = capacity
        self.data: dict[int, int] = {}  # insertion order = recency order

    def get(self, key: int) -> int:
        if key not in self.data:
            return -1
        value = self.data.pop(key)  # re-insert to mark as most recent
        self.data[key] = value
        return value

    def put(self, key: int, value: int) -> None:
        if key in self.data:
            self.data.pop(key)
        self.data[key] = value
        if len(self.data) > self.capacity:
            oldest = next(iter(self.data))  # first key = least recent
            del self.data[oldest]


# --- Tests: don't edit below this line ---------------------------------------


def test_leetcode_example():
    cache = LRUCache(2)
    cache.put(1, 1)
    cache.put(2, 2)
    assert cache.get(1) == 1
    cache.put(3, 3)  # evicts 2
    assert cache.get(2) == -1
    cache.put(4, 4)  # evicts 1
    assert cache.get(1) == -1
    assert cache.get(3) == 3
    assert cache.get(4) == 4


def test_update_existing_key_refreshes_it():
    cache = LRUCache(2)
    cache.put(1, 1)
    cache.put(2, 2)
    cache.put(1, 10)  # update: 1 becomes most recent
    cache.put(3, 3)  # so 2 is evicted
    assert cache.get(1) == 10
    assert cache.get(2) == -1


def test_capacity_one():
    cache = LRUCache(1)
    cache.put(1, 1)
    cache.put(2, 2)
    assert cache.get(1) == -1
    assert cache.get(2) == 2
