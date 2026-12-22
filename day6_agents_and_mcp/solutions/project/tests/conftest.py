"""Test fixtures: a scripted fake OpenAI server.

No test calls a real model. A test gives the fake server a *script*: one
entry per expected chat request, answered in order:

    "Some text"                                          a normal reply
    {"tool_calls": [("revenue_by", {"dimension": "region"})]}
                                                         tool call(s)
    500                                                  an HTTP error

The test modules have a small `tool(name, **args)` helper for the second form.

Note: no `import report_agent` here. This file loads before pytest sets up
the import path for the package.
"""

import json

import httpx
import pytest
from openai import AsyncOpenAI


class FakeOpenAI:
    def __init__(self, script: list):
        self.script = list(script)
        self.requests: list[dict] = []  # parsed JSON bodies, in order
        self._ids = iter(range(1, 10_000))

    def __call__(self, request: httpx.Request) -> httpx.Response:
        body = json.loads(request.content)
        self.requests.append(body)
        if not self.script:
            raise AssertionError("fake server got more requests than scripted")
        step = self.script.pop(0)
        if isinstance(step, int):
            return httpx.Response(step, json={"error": {"message": f"fake {step}"}})
        if isinstance(step, str):
            message = {"role": "assistant", "content": step}
            finish = "stop"
        else:
            message = {
                "role": "assistant",
                "content": None,
                "tool_calls": [
                    {
                        "id": f"call_{next(self._ids)}",
                        "type": "function",
                        "function": {"name": name, "arguments": json.dumps(args)},
                    }
                    for name, args in step["tool_calls"]
                ],
            }
            finish = "tool_calls"
        return httpx.Response(
            200,
            json={
                "id": "cmpl-1",
                "object": "chat.completion",
                "created": 1,
                "model": body["model"],
                "choices": [{"index": 0, "message": message, "finish_reason": finish}],
                "usage": {
                    "prompt_tokens": 10,
                    "completion_tokens": 5,
                    "total_tokens": 15,
                },
            },
        )


@pytest.fixture
def fake_llm():
    """fake_llm(script) -> (server, AsyncOpenAI client wired to it)."""

    def factory(script: list) -> tuple[FakeOpenAI, AsyncOpenAI]:
        server = FakeOpenAI(script)
        client = AsyncOpenAI(
            base_url="https://fake.local/v1",
            api_key="test",
            max_retries=0,
            http_client=httpx.AsyncClient(transport=httpx.MockTransport(server)),
        )
        return server, client

    return factory
