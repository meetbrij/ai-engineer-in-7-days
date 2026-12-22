"""P06 - Trace LLM and Tool Calls with OpenTelemetry  [Medium]  - SOLUTION

Original problem (not from LeetCode).

Wrap LLM calls and tool calls in OpenTelemetry spans that follow the GenAI
semantic conventions, so any tracing backend can show model, tokens and
tools.

traced_chat(tracer, client, *, model, messages, provider="openai") -> str
  - Span name f"chat {model}", kind SpanKind.CLIENT.
  - Before the call set: "gen_ai.operation.name" = "chat",
    "gen_ai.provider.name" = provider, "gen_ai.request.model" = model.
  - Call client.chat.completions.create(model=model, messages=messages).
  - After it set: "gen_ai.response.model" (response.model),
    "gen_ai.usage.input_tokens", "gen_ai.usage.output_tokens" (from usage),
    "gen_ai.response.finish_reasons" = [finish_reason of choice 0].
  - Return the reply text.
  - If the call raises: record the exception on the span, set the span
    status to StatusCode.ERROR, set "error.type" to the exception's class
    name, and re-raise.

traced_tool(tracer, name, fn, arguments, call_id) -> str
  - Span name f"execute_tool {name}" (kind INTERNAL, the default), with
    "gen_ai.operation.name" = "execute_tool", "gen_ai.tool.name" = name,
    "gen_ai.tool.call.id" = call_id.
  - Return str(fn(**arguments)).
  - If fn raises: record the exception, status ERROR, "error.type" = class
    name, and RETURN f"error: {ClassName}: {message}" (a failed tool is a
    result for the model, not a crash).

Spans opened inside each other nest automatically (start_as_current_span).

Concepts: OpenTelemetry spans, attributes, status, semantic conventions.

Run the tests:
    uv run pytest day7_production_and_cloud/solutions/p06_otel_tracing.py
"""

import json

import httpx
import pytest
from openai import OpenAI
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter
from opentelemetry.trace import SpanKind, StatusCode, Tracer


def traced_chat(
    tracer: Tracer,
    client: OpenAI,
    *,
    model: str,
    messages: list[dict],
    provider: str = "openai",
) -> str:
    with tracer.start_as_current_span(f"chat {model}", kind=SpanKind.CLIENT) as span:
        span.set_attribute("gen_ai.operation.name", "chat")
        span.set_attribute("gen_ai.provider.name", provider)
        span.set_attribute("gen_ai.request.model", model)
        try:
            response = client.chat.completions.create(model=model, messages=messages)
        except Exception as exc:
            span.record_exception(exc)
            span.set_status(StatusCode.ERROR)
            span.set_attribute("error.type", type(exc).__name__)
            raise
        span.set_attribute("gen_ai.response.model", response.model)
        span.set_attribute("gen_ai.usage.input_tokens", response.usage.prompt_tokens)
        span.set_attribute(
            "gen_ai.usage.output_tokens", response.usage.completion_tokens
        )
        span.set_attribute(
            "gen_ai.response.finish_reasons", [response.choices[0].finish_reason]
        )
        return response.choices[0].message.content or ""


def traced_tool(tracer: Tracer, name: str, fn, arguments: dict, call_id: str) -> str:
    with tracer.start_as_current_span(f"execute_tool {name}") as span:
        span.set_attribute("gen_ai.operation.name", "execute_tool")
        span.set_attribute("gen_ai.tool.name", name)
        span.set_attribute("gen_ai.tool.call.id", call_id)
        try:
            return str(fn(**arguments))
        except Exception as exc:
            span.record_exception(exc)
            span.set_status(StatusCode.ERROR)
            span.set_attribute("error.type", type(exc).__name__)
            return f"error: {type(exc).__name__}: {exc}"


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


@pytest.fixture
def tracing():
    exporter = InMemorySpanExporter()
    provider = TracerProvider()
    provider.add_span_processor(SimpleSpanProcessor(exporter))
    return provider.get_tracer("test"), exporter


def test_chat_span(tracing):
    tracer, exporter = tracing
    script = Script(completion("Shipped."))
    messages = [{"role": "user", "content": "Where?"}]
    text = traced_chat(
        tracer,
        fake_client(script),
        model="qwen3:8b",
        messages=messages,
        provider="ollama",
    )
    assert text == "Shipped."
    assert script.bodies[0]["messages"] == messages
    [span] = exporter.get_finished_spans()
    assert span.name == "chat qwen3:8b"
    assert span.kind == SpanKind.CLIENT
    assert dict(span.attributes) == {
        "gen_ai.operation.name": "chat",
        "gen_ai.provider.name": "ollama",
        "gen_ai.request.model": "qwen3:8b",
        "gen_ai.response.model": "m",
        "gen_ai.usage.input_tokens": 10,
        "gen_ai.usage.output_tokens": 5,
        "gen_ai.response.finish_reasons": ("stop",),
    }
    assert span.status.status_code != StatusCode.ERROR


def test_chat_error(tracing):
    tracer, exporter = tracing
    failing = fake_client(
        Script(httpx.Response(500, json={"error": {"message": "down"}}))
    )
    with pytest.raises(Exception) as info:
        traced_chat(tracer, failing, model="m", messages=[])
    [span] = exporter.get_finished_spans()
    assert span.status.status_code == StatusCode.ERROR
    assert span.attributes["error.type"] == type(info.value).__name__
    assert span.events[0].name == "exception"
    assert "gen_ai.usage.input_tokens" not in span.attributes


def test_tool_span(tracing):
    tracer, exporter = tracing
    result = traced_tool(
        tracer,
        "get_order",
        lambda order_id: {"id": order_id},
        {"order_id": "A1"},
        "call_1",
    )
    assert result == "{'id': 'A1'}"
    [span] = exporter.get_finished_spans()
    assert span.name == "execute_tool get_order"
    assert span.kind == SpanKind.INTERNAL
    assert dict(span.attributes) == {
        "gen_ai.operation.name": "execute_tool",
        "gen_ai.tool.name": "get_order",
        "gen_ai.tool.call.id": "call_1",
    }


def test_tool_error_becomes_result(tracing):
    tracer, exporter = tracing

    def broken():
        raise TimeoutError("db slow")

    assert (
        traced_tool(tracer, "broken", broken, {}, "c9")
        == "error: TimeoutError: db slow"
    )
    [span] = exporter.get_finished_spans()
    assert span.status.status_code == StatusCode.ERROR
    assert span.attributes["error.type"] == "TimeoutError"


def test_spans_nest(tracing):
    tracer, exporter = tracing
    with tracer.start_as_current_span("handle_question"):
        traced_tool(tracer, "t", lambda: "ok", {}, "c1")
        traced_chat(
            tracer, fake_client(Script(completion("hi"))), model="m", messages=[]
        )
    tool, chat, root = exporter.get_finished_spans()
    assert root.name == "handle_question"
    assert tool.parent.span_id == root.context.span_id
    assert chat.parent.span_id == root.context.span_id
    assert len({s.context.trace_id for s in (tool, chat, root)}) == 1
