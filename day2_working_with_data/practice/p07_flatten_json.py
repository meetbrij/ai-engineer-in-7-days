"""P07 - Flatten Nested JSON  [Medium]

Original problem (not from LeetCode).

APIs return nested JSON, but spreadsheets, CSV exports and many search
indexes want flat key/value pairs. Write flatten(data) that turns nested
dicts and lists into a single flat dict with dotted keys:

    {"user": {"id": 7, "tags": ["a", "b"]}, "ok": True}
    -> {"user.id": 7, "user.tags.0": "a", "user.tags.1": "b", "ok": True}

Rules:
  - dict keys are joined with sep (default ".")
  - list items use their index as the key part
  - empty dicts and empty lists are kept as values: {"meta": {}} -> {"meta": {}}
  - scalars (str, int, float, bool, None) are leaves
  - the top-level input is always a dict or a list

Hint: recursion. A helper _flatten(value, prefix, out) that writes into
one output dict keeps it simple.

Concepts: recursion, isinstance, dict/list traversal, keyword arguments.

Run the tests:
    uv run pytest day2_working_with_data/practice/p07_flatten_json.py
"""

import json


def flatten(data: dict | list, sep: str = ".") -> dict:
    # Write your solution here.
    raise NotImplementedError


# --- Tests: don't edit below this line ---------------------------------------


def test_example():
    data = {"user": {"id": 7, "tags": ["a", "b"]}, "ok": True}
    assert flatten(data) == {
        "user.id": 7,
        "user.tags.0": "a",
        "user.tags.1": "b",
        "ok": True,
    }


def test_api_response():
    payload = json.loads(
        '{"order": {"id": "O1",'
        ' "items": [{"sku": "A", "qty": 2}, {"sku": "B", "qty": 1}],'
        ' "shipping": {"address": {"city": "Pune", "zip": null}}}}'
    )
    assert flatten(payload) == {
        "order.id": "O1",
        "order.items.0.sku": "A",
        "order.items.0.qty": 2,
        "order.items.1.sku": "B",
        "order.items.1.qty": 1,
        "order.shipping.address.city": "Pune",
        "order.shipping.address.zip": None,
    }


def test_empty_containers_are_kept():
    assert flatten({"meta": {}, "tags": [], "n": 0}) == {"meta": {}, "tags": [], "n": 0}


def test_top_level_list_and_custom_sep():
    assert flatten([{"a": 1}, [2, 3]], sep="/") == {"0/a": 1, "1/0": 2, "1/1": 3}


def test_empty_input():
    assert flatten({}) == {}
    assert flatten([]) == {}


def test_does_not_modify_input():
    data = {"a": {"b": [1]}}
    flatten(data)
    assert data == {"a": {"b": [1]}}
