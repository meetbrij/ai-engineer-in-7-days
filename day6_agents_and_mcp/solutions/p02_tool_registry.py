'''P02 - A Tool Registry with Validation  [Medium]  - SOLUTION

Original problem (not from LeetCode).

An agent's tools need three things: a schema for the model, argument
validation, and errors that come back as text instead of crashing the loop.
Build a registry with a decorator:

    registry = ToolRegistry()

    @registry.tool
    def refund_quote(order_id: str, quantity: int = 1) -> dict:
        """Calculate the refund for returning items."""
        ...

    registry.schemas()      # OpenAI tool definitions, in registration order
    registry.execute("refund_quote", '{"order_id": "ORD-1"}')   # -> a string

tool(fn)
  - Registers fn under fn.__name__ and returns fn unchanged (so it's still
    callable). Registering the same name twice raises ValueError.
  - Build a Pydantic model for the arguments from the signature with
    pydantic.create_model(f"{name}_args", param=(annotation, default), ...)
    (use ... as the default for required parameters).

schemas() -> list[dict]
  - {"type": "function", "function": {"name", "description", "parameters"}}
    where description is the first line of the docstring ("" if none) and
    parameters is the args model's model_json_schema().

execute(name, arguments) -> str        (never raises)
  - arguments is the JSON string from the model.
  - unknown tool         -> "error: unknown tool 'name'"
  - not valid JSON       -> "error: arguments are not valid JSON"
  - JSON but not object  -> "error: arguments must be a JSON object"
  - validation fails     -> "error: invalid arguments: " + one "field: message"
                            per error, joined with "; "
  - the function raises  -> "error: ExceptionType: message"
  - otherwise: a str result is returned as is, anything else as
    json.dumps(result).

names: a property listing the registered names.

Concepts: decorators, pydantic.create_model, inspect, defensive code.

Run the tests:
    uv run pytest day6_agents_and_mcp/solutions/p02_tool_registry.py
'''

import inspect
import json

import pytest
from pydantic import ValidationError, create_model


class ToolRegistry:
    def __init__(self):
        self._tools: dict[str, tuple] = {}  # name -> (fn, args model)

    def tool(self, fn):
        name = fn.__name__
        if name in self._tools:
            raise ValueError(f"tool {name!r} is already registered")
        fields = {}
        for param in inspect.signature(fn).parameters.values():
            default = ... if param.default is param.empty else param.default
            fields[param.name] = (param.annotation, default)
        args_model = create_model(f"{name}_args", **fields)
        self._tools[name] = (fn, args_model)
        return fn

    @property
    def names(self) -> list[str]:
        return list(self._tools)

    def schemas(self) -> list[dict]:
        result = []
        for name, (fn, args_model) in self._tools.items():
            doc = (fn.__doc__ or "").strip()
            result.append(
                {
                    "type": "function",
                    "function": {
                        "name": name,
                        "description": doc.splitlines()[0] if doc else "",
                        "parameters": args_model.model_json_schema(),
                    },
                }
            )
        return result

    def execute(self, name: str, arguments: str) -> str:
        if name not in self._tools:
            return f"error: unknown tool {name!r}"
        fn, args_model = self._tools[name]
        try:
            raw = json.loads(arguments)
        except json.JSONDecodeError:
            return "error: arguments are not valid JSON"
        if not isinstance(raw, dict):
            return "error: arguments must be a JSON object"
        try:
            args = args_model.model_validate(raw)
        except ValidationError as exc:
            problems = [
                f"{'.'.join(map(str, e['loc']))}: {e['msg']}" for e in exc.errors()
            ]
            return "error: invalid arguments: " + "; ".join(problems)
        try:
            result = fn(**dict(args))
        except Exception as exc:  # the model should see the failure, not crash
            return f"error: {type(exc).__name__}: {exc}"
        return result if isinstance(result, str) else json.dumps(result)


# --- Tests: don't edit below this line ---------------------------------------


def make():
    registry = ToolRegistry()

    @registry.tool
    def refund_quote(order_id: str, quantity: int = 1) -> dict:
        """Calculate the refund for returning items.

        More detail here.
        """
        if order_id == "ORD-404":
            raise KeyError(order_id)
        return {"order_id": order_id, "amount": 10.0 * quantity}

    @registry.tool
    def order_status(order_id: str) -> str:
        return "shipped"

    return registry, refund_quote


def test_decorator_returns_function():
    _, refund_quote = make()
    assert refund_quote("ORD-1", 2) == {"order_id": "ORD-1", "amount": 20.0}


def test_names_and_duplicates():
    registry, refund_quote = make()
    assert registry.names == ["refund_quote", "order_status"]
    with pytest.raises(ValueError):
        registry.tool(refund_quote)


def test_schemas():
    registry, _ = make()
    first, second = registry.schemas()
    assert first["type"] == "function"
    assert first["function"]["name"] == "refund_quote"
    assert (
        first["function"]["description"] == "Calculate the refund for returning items."
    )
    params = first["function"]["parameters"]
    assert params["required"] == ["order_id"]
    assert params["properties"]["quantity"]["default"] == 1
    assert params["properties"]["quantity"]["type"] == "integer"
    assert second["function"]["description"] == ""


def test_execute_success():
    registry, _ = make()
    assert registry.execute("refund_quote", '{"order_id": "ORD-1", "quantity": 3}') == (
        '{"order_id": "ORD-1", "amount": 30.0}'
    )
    assert registry.execute("order_status", '{"order_id": "ORD-1"}') == "shipped"


def test_execute_coerces_like_pydantic():
    registry, _ = make()
    result = json.loads(
        registry.execute("refund_quote", '{"order_id": "A", "quantity": "2"}')
    )
    assert result["amount"] == 20.0


@pytest.mark.parametrize(
    ("name", "arguments", "expected"),
    [
        ("delete_all", "{}", "error: unknown tool 'delete_all'"),
        ("refund_quote", "{not json", "error: arguments are not valid JSON"),
        ("refund_quote", "[1, 2]", "error: arguments must be a JSON object"),
        (
            "refund_quote",
            '{"quantity": "lots"}',
            "error: invalid arguments: order_id: Field required; "
            "quantity: Input should be a valid integer, "
            "unable to parse string as an integer",
        ),
        ("refund_quote", '{"order_id": "ORD-404"}', "error: KeyError: 'ORD-404'"),
    ],
)
def test_execute_errors(name, arguments, expected):
    registry, _ = make()
    assert registry.execute(name, arguments) == expected
