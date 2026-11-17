"""P22 - LRU Cache  [Medium (stretch)]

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
    uv run pytest day1_python_core/practice/p22_lru_cache.py
"""


class Node:
    def __init__(self, key: int, val: int):
        self.key = key
        self.val = val
        self.prev = None
        self.next = None


class LRUCache:
    def __init__(self, capacity: int):
        self.capacity = capacity
        self.cache = {}  # Maps key -> Node

        # Initialize dummy boundary nodes
        self.head = Node(0, 0)
        self.tail = Node(0, 0)
        self.head.next = self.tail
        self.tail.prev = self.head

    # Helper 1: Insert a node right at the front (Head = Most Recent)
    def _add(self, node: Node) -> None:
        nxt = self.head.next

        self.head.next = node
        node.prev = self.head
        node.next = nxt
        nxt.prev = node

    # Helper 2: Unlink a node from its neighbors completely
    def _remove(self, node: Node) -> None:
        prev_node = node.prev
        nxt_node = node.next

        prev_node.next = nxt_node
        nxt_node.prev = prev_node

    def get(self, key: int) -> int:
        if key in self.cache:
            node = self.cache[key]
            # Since it was accessed, move it to the front
            self._remove(node)
            self._add(node)
            return node.val
        return -1

    def put(self, key: int, value: int) -> None:
        # If key already exists, delete the old node version
        if key in self.cache:
            self._remove(self.cache[key])

        # Create the new node and place it at the front
        new_node = Node(key, value)
        self._add(new_node)
        self.cache[key] = new_node

        # If we exceeded capacity, evict the oldest node (at the Tail)
        if len(self.cache) > self.capacity:
            lru_node = self.tail.prev
            self._remove(lru_node)
            del self.cache[lru_node.key]  # Delete from hash map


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
