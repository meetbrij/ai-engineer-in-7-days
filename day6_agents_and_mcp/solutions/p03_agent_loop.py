"""P03 - The Agent Loop  [Medium]  - SOLUTION

Original problem (not from LeetCode).

Write the loop at the heart of every agent.

    run_agent(client, messages, tools, execute, *, model, max_steps=6) -> AgentRun

  - client: an openai.OpenAI client. tools: OpenAI tool definitions.
    execute(name, arguments_json) -> str runs one tool (like p02's
    registry.execute). messages: the starting conversation.
  - Don't modify the caller's messages list: work on a copy.
  - Each step makes ONE call:
        client.chat.completions.create(model=model, messages=..., tools=tools,
                                       temperature=0)
  - If the reply has no tool calls, the run is finished: answer is the
    reply's content, stopped is False.
  - Otherwise append the assistant message as a plain dict:
        {"role": "assistant", "content": <content or None>,
         "tool_calls": [{"id": ..., "type": "function",
                         "function": {"name": ..., "arguments": ...}}, ...]}
    then run EVERY tool call in order with execute(), appending
        {"role": "tool", "tool_call_id": <id>, "content": <result>}
    after each, and record a ToolStep(step, name, arguments, result) in
    the trace (arguments is the raw JSON string). Then loop.
  - After max_steps calls without a final answer: answer None,
    stopped True. Raise ValueError if max_steps < 1.
  - AgentRun.steps is the number of LLM calls made, and AgentRun.messages
    is the full conversation including the final assistant reply (as
    {"role": "assistant", "content": answer}) when there is one.

Concepts: loops with exit conditions, the tool-calling protocol, traces.

Run the tests:
    uv run pytest day6_agents_and_mcp/solutions/p03_agent_loop.py
"""

import json
from collections.abc import Callable
from dataclasses import dataclass, field

import httpx
import pytest
from openai import OpenAI


@dataclass
class ToolStep:
    step: int
    name: str
    arguments: str
    result: str


@dataclass
class AgentRun:
    answer: str | None
    stopped: bool
    steps: int
    trace: list[ToolStep] = field(default_factory=list)
    messages: list[dict] = field(default_factory=list)


def run_agent(
    client: OpenAI,
    messages: list[dict],
    tools: list[dict],
    execute: Callable[[str, str], str],
    *,
    model: str,
    max_steps: int = 6,
) -> AgentRun:
    if max_steps < 1:
        raise ValueError("max_steps must be at least 1")
    history = list(messages)
    trace: list[ToolStep] = []
    for step in range(1, max_steps + 1):
        response = client.chat.completions.create(
            model=model, messages=history, tools=tools, temperature=0
        )
        message = response.choices[0].message
        if not message.tool_calls:
            history.append({"role": "assistant", "content": message.content})
            return AgentRun(message.content, False, step, trace, history)

        history.append(
            {
                "role": "assistant",
                "content": message.content,
                "tool_calls": [
                    {
                        "id": call.id,
                        "type": "function",
                        "function": {
                            "name": call.function.name,
                            "arguments": call.function.arguments,
                        },
                    }
                    for call in message.tool_calls
                ],
            }
        )
        for call in message.tool_calls:
            result = execute(call.function.name, call.function.arguments)
            trace.append(
                ToolStep(step, call.function.name, call.function.arguments, result)
            )
            history.append({"role": "tool", "tool_call_id": call.id, "content": result})
    return AgentRun(None, True, max_steps, trace, history)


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


TOOLS = [{"type": "function", "function": {"name": "lookup", "parameters": {}}}]
START = [{"role": "user", "content": "Where is ORD-1?"}]


def fake_execute(log):
    def execute(name, arguments):
        log.append((name, arguments))
        return f"{name} result for {json.loads(arguments).get('id', '?')}"

    return execute


def test_answer_without_tools():
    script = Script(completion("Hello!"))
    run = run_agent(fake_client(script), START, TOOLS, fake_execute([]), model="m")
    assert (run.answer, run.stopped, run.steps, run.trace) == ("Hello!", False, 1, [])
    body = script.bodies[0]
    assert body["model"] == "m"
    assert body["temperature"] == 0
    assert body["tools"] == TOOLS
    assert body["messages"] == START
    assert run.messages == START + [{"role": "assistant", "content": "Hello!"}]


def test_tool_then_answer():
    script = Script(
        completion(tool_calls=[("call_1", "lookup", {"id": "ORD-1"})]),
        completion("It shipped."),
    )
    log = []
    original = list(START)
    run = run_agent(fake_client(script), START, TOOLS, fake_execute(log), model="m")
    assert START == original  # caller's list untouched
    assert run.answer == "It shipped."
    assert run.steps == 2
    assert log == [("lookup", '{"id": "ORD-1"}')]
    assert run.trace == [
        ToolStep(1, "lookup", '{"id": "ORD-1"}', "lookup result for ORD-1")
    ]
    second = script.bodies[1]["messages"]
    assert second[1] == {
        "role": "assistant",
        "content": None,
        "tool_calls": [
            {
                "id": "call_1",
                "type": "function",
                "function": {"name": "lookup", "arguments": '{"id": "ORD-1"}'},
            }
        ],
    }
    assert second[2] == {
        "role": "tool",
        "tool_call_id": "call_1",
        "content": "lookup result for ORD-1",
    }


def test_several_tool_calls_in_one_turn():
    script = Script(
        completion(
            "Checking both.",
            tool_calls=[("a", "lookup", {"id": "1"}), ("b", "stock", {"id": "2"})],
        ),
        completion("Done."),
    )
    log = []
    run = run_agent(fake_client(script), START, TOOLS, fake_execute(log), model="m")
    assert [name for name, _ in log] == ["lookup", "stock"]
    assert [m["role"] for m in run.messages] == [
        "user",
        "assistant",
        "tool",
        "tool",
        "assistant",
    ]
    assert run.messages[1]["content"] == "Checking both."
    assert [m["tool_call_id"] for m in run.messages[2:4]] == ["a", "b"]
    assert [s.step for s in run.trace] == [1, 1]


def test_step_limit():
    loop = [completion(tool_calls=[(f"c{i}", "lookup", {"id": i})]) for i in range(3)]
    script = Script(*loop)
    run = run_agent(
        fake_client(script), START, TOOLS, fake_execute([]), model="m", max_steps=3
    )
    assert (run.answer, run.stopped, run.steps) == (None, True, 3)
    assert len(run.trace) == 3
    assert len(script.bodies) == 3
    assert run.messages[-1]["role"] == "tool"


def test_invalid_max_steps():
    with pytest.raises(ValueError):
        run_agent(
            fake_client(Script()),
            START,
            TOOLS,
            fake_execute([]),
            model="m",
            max_steps=0,
        )
