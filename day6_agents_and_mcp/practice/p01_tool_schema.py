'''P01 - A Tool Schema from a Function  [Medium]

Original problem (not from LeetCode).

Writing JSON Schemas for tools by hand is tedious and drifts out of sync
with the code. Generate an OpenAI tool definition from a plain Python
function instead, the way agent frameworks do:

    def get_weather(city: str, unit: Literal["c", "f"] = "c") -> str:
        """Current weather for a city.

        Args:
            city: City name, e.g. Paris
            unit: Temperature unit
        """

    function_to_tool(get_weather) == {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "Current weather for a city.",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {"type": "string", "description": "City name, e.g. Paris"},
                    "unit": {"type": "string", "enum": ["c", "f"],
                             "description": "Temperature unit", "default": "c"},
                },
                "required": ["city"],
                "additionalProperties": False,
            },
        },
    }

Rules:
  - name: the function's name. description: the docstring up to the first
    blank line, with whitespace collapsed to single spaces. A function with
    no docstring raises ValueError (the model needs a description).
  - Parameters in signature order. Types:
        str -> {"type": "string"}     int -> {"type": "integer"}
        float -> {"type": "number"}   bool -> {"type": "boolean"}
        list[X] (X one of the four above) -> {"type": "array", "items": <X>}
        Literal["a", "b"] -> {"type": "string", "enum": ["a", "b"]}
        Literal[1, 2] -> {"type": "integer", "enum": [1, 2]}
        X | None -> the schema of X
  - A parameter without a default is required. A parameter with a default
    is optional and gets "default": value, unless the default is None.
  - If the docstring has an "Args:" section, each line "name: text" in it
    adds "description": text to that parameter (key order: the type keys,
    then "description", then "default").
  - Raise TypeError, naming the parameter, for a missing annotation or an
    unsupported type, and for *args / **kwargs.

Concepts: inspect.signature, typing.get_type_hints, get_origin / get_args.

Run the tests:
    uv run pytest day6_agents_and_mcp/practice/p01_tool_schema.py
'''

import inspect
import re
import types
from typing import Literal, Union, get_args, get_origin, get_type_hints

import pytest


def function_to_tool(fn) -> dict:
    raise NotImplementedError


# --- Tests: don't edit below this line ---------------------------------------


def get_weather(city: str, unit: Literal["c", "f"] = "c") -> str:
    """Current weather for a city.

    Args:
        city: City name, e.g. Paris
        unit: Temperature unit
    """


def test_docstring_example():
    assert function_to_tool(get_weather) == {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "Current weather for a city.",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {"type": "string", "description": "City name, e.g. Paris"},
                    "unit": {
                        "type": "string",
                        "enum": ["c", "f"],
                        "description": "Temperature unit",
                        "default": "c",
                    },
                },
                "required": ["city"],
                "additionalProperties": False,
            },
        },
    }


def search_orders(
    customer_id: int,
    statuses: list[str],
    min_total: float = 0.0,
    include_archived: bool = False,
    priority: Literal[1, 2, 3] | None = None,
    note: str | None = None,
):
    """Search a customer's orders
    by status.

    Longer explanation that is not part of the description.
    """


def test_types_defaults_and_description():
    fn = function_to_tool(search_orders)["function"]
    assert fn["description"] == "Search a customer's orders by status."
    params = fn["parameters"]
    assert params["properties"] == {
        "customer_id": {"type": "integer"},
        "statuses": {"type": "array", "items": {"type": "string"}},
        "min_total": {"type": "number", "default": 0.0},
        "include_archived": {"type": "boolean", "default": False},
        "priority": {"type": "integer", "enum": [1, 2, 3]},
        "note": {"type": "string"},
    }
    assert params["required"] == ["customer_id", "statuses"]
    assert list(params["properties"]) == [
        "customer_id",
        "statuses",
        "min_total",
        "include_archived",
        "priority",
        "note",
    ]


def test_no_parameters():
    def ping() -> str:
        """Check the service is up."""

    params = function_to_tool(ping)["function"]["parameters"]
    assert params == {
        "type": "object",
        "properties": {},
        "required": [],
        "additionalProperties": False,
    }


def test_no_docstring():
    def nodoc(x: int):
        pass

    with pytest.raises(ValueError):
        function_to_tool(nodoc)


def test_missing_annotation_names_the_parameter():
    def f(order_id):
        """Doc."""

    with pytest.raises(TypeError, match="order_id"):
        function_to_tool(f)


def test_unsupported_types():
    def f(data: dict):
        """Doc."""

    def g(items: list[dict]):
        """Doc."""

    def h(*ids: int):
        """Doc."""

    for fn in (f, g, h):
        with pytest.raises(TypeError):
            function_to_tool(fn)
