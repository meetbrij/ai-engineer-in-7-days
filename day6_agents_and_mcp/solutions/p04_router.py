"""P04 - A Router with Structured Output  [Easy]  - SOLUTION

Original problem (not from LeetCode).

Routing sends each input to the right handler. Classify with
schema-constrained output (Day 4), fall back safely, and count decisions.

    router = Router(client, model="m",
                    routes={"billing": "payments, invoices, charges",
                            "technical": "bugs, crashes, errors"},
                    fallback="human")
    label, reason = router.classify("The app crashes")

classify(text) -> tuple[str, str]
  - One call: client.chat.completions.create(model=..., temperature=0,
    messages=build_messages(text), response_format=<json_schema>) where the
    json_schema is {"name": "route", "schema": SCHEMA} and SCHEMA is
        {"type": "object",
         "properties": {"label": {"type": "string", "enum": [<route names>]},
                        "reason": {"type": "string"}},
         "required": ["label", "reason"], "additionalProperties": False}
  - Parse the reply as JSON. Return (label, reason). If the reply isn't
    valid JSON, isn't an object, or the label isn't a known route, return
    (fallback, "invalid classifier output").

build_messages(text) -> list[dict]
  - A system message: "Classify the user's message into one route.\n"
    followed by one line per route, "- name: description", in the given
    order. Then the user message with the text.

handle(text, handlers) -> tuple[str, str]
  - Classify, call handlers[label](text), return (label, result). Count
    every label in self.stats (a collections.Counter). A label with no
    handler raises KeyError.

The fallback must not be one of the routes (ValueError in __init__).

Concepts: structured output, safe defaults, Counter.

Run the tests:
    uv run pytest day6_agents_and_mcp/solutions/p04_router.py
"""

import json
from collections import Counter
from collections.abc import Callable

import httpx
import pytest
from openai import OpenAI


class Router:
    def __init__(
        self,
        client: OpenAI,
        model: str,
        routes: dict[str, str],
        fallback: str = "human",
    ):
        if fallback in routes:
            raise ValueError("the fallback must not be one of the routes")
        self.client = client
        self.model = model
        self.routes = routes
        self.fallback = fallback
        self.stats: Counter[str] = Counter()
        self.schema = {
            "type": "object",
            "properties": {
                "label": {"type": "string", "enum": list(routes)},
                "reason": {"type": "string"},
            },
            "required": ["label", "reason"],
            "additionalProperties": False,
        }

    def build_messages(self, text: str) -> list[dict]:
        lines = [
            f"- {name}: {description}" for name, description in self.routes.items()
        ]
        system = "Classify the user's message into one route.\n" + "\n".join(lines)
        return [
            {"role": "system", "content": system},
            {"role": "user", "content": text},
        ]

    def classify(self, text: str) -> tuple[str, str]:
        response = self.client.chat.completions.create(
            model=self.model,
            temperature=0,
            messages=self.build_messages(text),
            response_format={
                "type": "json_schema",
                "json_schema": {"name": "route", "schema": self.schema},
            },
        )
        try:
            data = json.loads(response.choices[0].message.content or "")
        except json.JSONDecodeError:
            return self.fallback, "invalid classifier output"
        if not isinstance(data, dict) or data.get("label") not in self.routes:
            return self.fallback, "invalid classifier output"
        return data["label"], str(data.get("reason", ""))

    def handle(
        self, text: str, handlers: dict[str, Callable[[str], str]]
    ) -> tuple[str, str]:
        label, _ = self.classify(text)
        self.stats[label] += 1
        return label, handlers[label](text)


# --- Tests: don't edit below this line ---------------------------------------


def fake_client(handler) -> OpenAI:
    """An OpenAI client whose chat requests go to handler(body) -> httpx.Response."""

    def transport(request: httpx.Request) -> httpx.Response:
        return handler(json.loads(request.content))

    return OpenAI(
        base_url="https://fake.local/v1",
        api_key="test",
        max_retries=0,
        http_client=httpx.Client(transport=httpx.MockTransport(transport)),
    )


def completion(content=None, tool_calls=None):
    """A chat completion: text, or tool calls given as [(id, name, args), ...]."""
    message = {"role": "assistant", "content": content}
    if tool_calls:
        message["tool_calls"] = [
            {
                "id": call_id,
                "type": "function",
                "function": {
                    "name": name,
                    "arguments": args if isinstance(args, str) else json.dumps(args),
                },
            }
            for call_id, name, args in tool_calls
        ]
    return httpx.Response(
        200,
        json={
            "id": "c1",
            "object": "chat.completion",
            "created": 0,
            "model": "m",
            "choices": [
                {
                    "index": 0,
                    "message": message,
                    "finish_reason": "tool_calls" if tool_calls else "stop",
                }
            ],
            "usage": {"prompt_tokens": 10, "completion_tokens": 5, "total_tokens": 15},
        },
    )


class Script:
    """Answers requests with the given responses in order and records bodies."""

    def __init__(self, *responses):
        self.responses = list(responses)
        self.bodies: list[dict] = []

    def __call__(self, body: dict) -> httpx.Response:
        self.bodies.append(body)
        return self.responses.pop(0)


ROUTES = {
    "billing": "payments, invoices, charges",
    "technical": "bugs, crashes, errors",
}
HANDLERS = {
    "billing": lambda t: "billing team",
    "technical": lambda t: "tech agent",
    "human": lambda t: "human queue",
}


def router_with(*replies):
    script = Script(*[completion(r) for r in replies])
    return Router(fake_client(script), "m", ROUTES), script


def test_build_messages():
    router, _ = router_with()
    assert router.build_messages("hi") == [
        {
            "role": "system",
            "content": "Classify the user's message into one route.\n"
            "- billing: payments, invoices, charges\n"
            "- technical: bugs, crashes, errors",
        },
        {"role": "user", "content": "hi"},
    ]


def test_classify_sends_schema():
    router, script = router_with('{"label": "technical", "reason": "crash"}')
    assert router.classify("The app crashes") == ("technical", "crash")
    body = script.bodies[0]
    assert body["temperature"] == 0
    assert body["response_format"]["type"] == "json_schema"
    schema = body["response_format"]["json_schema"]["schema"]
    assert body["response_format"]["json_schema"]["name"] == "route"
    assert schema["properties"]["label"]["enum"] == ["billing", "technical"]
    assert schema["required"] == ["label", "reason"]
    assert schema["additionalProperties"] is False


@pytest.mark.parametrize(
    "reply",
    ["not json", "[1]", '{"label": "sales", "reason": "x"}', '{"reason": "no label"}'],
)
def test_fallback(reply):
    router, _ = router_with(reply)
    assert router.classify("?") == ("human", "invalid classifier output")


def test_handle_and_stats():
    router, _ = router_with(
        '{"label": "billing", "reason": "a"}',
        '{"label": "billing", "reason": "b"}',
        "garbage",
    )
    assert router.handle("charged twice", HANDLERS) == ("billing", "billing team")
    router.handle("refund?", HANDLERS)
    assert router.handle("asdf", HANDLERS) == ("human", "human queue")
    assert router.stats == {"billing": 2, "human": 1}


def test_missing_handler():
    router, _ = router_with('{"label": "technical", "reason": "x"}')
    with pytest.raises(KeyError):
        router.handle("crash", {"billing": lambda t: "x"})


def test_fallback_cannot_be_a_route():
    with pytest.raises(ValueError):
        Router(fake_client(Script()), "m", ROUTES, fallback="billing")
