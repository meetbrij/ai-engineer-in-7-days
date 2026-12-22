"""A scripted fake LLM, with embeddings and tool calls, for the Day 6 README.

Copy this file into playground/ (it replaces Day 5's copy: same chat and
embeddings fake, plus tool calls and an async client):

    cp day6_agents_and_mcp/fake_llm.py playground/

Chat, exactly as on Days 4 and 5:

    from fake_llm import fake_client
    client = fake_client(["Paris."])          # replies, used in order
    # client = OpenAI(base_url=..., api_key=...)   # <- the real thing

Tool calls: a reply made with `use_tool` (or `use_tools` for several at
once) comes back as a tool call instead of text, exactly as a real model's
would (finish_reason "tool_calls", message.tool_calls with ids):

    from fake_llm import fake_client, use_tool
    client = fake_client([use_tool("get_weather", city="Paris"), "It's sunny."])

`fake_async_client(...)` takes the same replies and returns an
`openai.AsyncOpenAI` client, for async code (LangGraph, MCP).

Embeddings, exactly as on Day 5:

    client = fake_client()
    client.embeddings.create(model="nomic-embed-text", input=["hi"])

`fake_client` returns a real `openai.OpenAI` client whose HTTP traffic goes
to a function in this file instead of the network (httpx.MockTransport, from
Day 3). Everything else (the SDK, the response objects, streaming) is real.

A chat reply can be:
  - a string: the assistant's answer
  - use_tool(...) / use_tools(...): one or more tool calls
  - a callable(messages) -> str or use_tool(...): compute the reply from the
    request (for example, from the last tool result)
  - an int: an HTTP error status, e.g. 429 or 500

The embeddings are a TOY: words are lower-cased, a tiny synonym table maps
some words to shared concepts ("refund", "reimburse" -> refund), stop words
are dropped, each concept gets its own dimension and every other word is
hashed into one of the remaining dimensions (1024 in total).

Usage numbers are estimated as about 4 characters per token, so they're
deterministic but not exact.
"""

import base64
import hashlib
import json
import math
import re
import struct
from collections.abc import Callable

import httpx
import openai

Reply = str | int | dict | Callable[[list[dict]], str | dict]


def use_tool(name: str, **arguments) -> dict:
    """A scripted reply that calls one tool: use_tool("get_weather", city="Paris")."""
    return {"tool_calls": [{"name": name, "arguments": arguments}]}


def use_tools(*calls: tuple[str, dict]) -> dict:
    """A scripted reply that calls several tools at once (parallel tool calls):
    use_tools(("get_weather", {"city": "Paris"}), ("get_time", {"tz": "CET"}))"""
    return {"tool_calls": [{"name": n, "arguments": a} for n, a in calls]}


def _tokens(text: str) -> int:
    return max(1, len(text) // 4)


def _prompt_tokens(messages: list[dict]) -> int:
    return sum(_tokens(m.get("content") or "") + 4 for m in messages)


DIMENSIONS = 1024

STOP_WORDS = set(
    "a an and are as at be by can do does for from has have how i if in is it "
    "its me my of on or our than that the their this to was we what when where "
    "which who will with you your".split()
)

# word -> concept: the toy's whole "understanding" of meaning
SYNONYMS = {
    "refund": "refund",
    "refunds": "refund",
    "refunded": "refund",
    "reimburse": "refund",
    "reimbursement": "refund",
    "money": "refund",
    "return": "return",
    "returns": "return",
    "returned": "return",
    "send": "return",
    "exchange": "return",
    "ship": "shipping",
    "shipping": "shipping",
    "shipped": "shipping",
    "delivery": "shipping",
    "deliver": "shipping",
    "delivered": "shipping",
    "courier": "shipping",
    "parcel": "shipping",
    "package": "shipping",
    "password": "login",
    "login": "login",
    "log": "login",
    "sign": "login",
    "signin": "login",
    "locked": "login",
    "account": "login",
    "cancel": "cancel",
    "cancellation": "cancel",
    "cancelled": "cancel",
    "subscription": "plan",
    "plan": "plan",
    "plans": "plan",
    "tier": "plan",
    "price": "price",
    "pricing": "price",
    "cost": "price",
    "costs": "price",
    "fee": "price",
    "fees": "price",
    "days": "day",
    "day": "day",
    "week": "day",
    "weeks": "day",
    "abroad": "international",
    "international": "international",
    "overseas": "international",
    "damaged": "damaged",
    "broken": "damaged",
    "defective": "damaged",
}


def toy_tokens(text: str) -> list[str]:
    """Lower-case words, stop words dropped, synonyms mapped to concepts."""
    words = re.findall(r"[a-z0-9]+(?:-[a-z0-9]+)*", text.lower())
    return [SYNONYMS.get(w, w) for w in words if w not in STOP_WORDS]


CONCEPTS = sorted(set(SYNONYMS.values()))  # each concept owns one dimension


def _dimension(token: str) -> int:
    if token in CONCEPTS:
        return CONCEPTS.index(token)
    digest = hashlib.md5(token.encode()).digest()
    spare = DIMENSIONS - len(CONCEPTS)
    return len(CONCEPTS) + int.from_bytes(digest[:4], "big") % spare


def toy_embed(text: str) -> list[float]:
    """A deterministic, L2-normalised 1024-dimensional vector for `text`."""
    vec = [0.0] * DIMENSIONS
    for token in toy_tokens(text):
        vec[_dimension(token)] += 1.0
    norm = math.sqrt(sum(v * v for v in vec))
    return [round(v / norm, 6) for v in vec] if norm else vec


def _embeddings_response(body: dict) -> httpx.Response:
    inputs = body["input"]
    if isinstance(inputs, str):
        inputs = [inputs]
    data = []
    for i, text in enumerate(inputs):
        vec = toy_embed(text)
        if body.get("encoding_format") == "base64":
            vec = base64.b64encode(struct.pack(f"<{len(vec)}f", *vec)).decode()
        data.append({"object": "embedding", "index": i, "embedding": vec})
    tokens = sum(_tokens(t) for t in inputs)
    return httpx.Response(
        200,
        json={
            "object": "list",
            "data": data,
            "model": body["model"],
            "usage": {"prompt_tokens": tokens, "total_tokens": tokens},
        },
    )


def _make_handler(replies: list[Reply] | None):
    queue = list(replies or [])
    requests: list[dict] = []
    call_ids = iter(range(1, 1_000_000))

    def handler(request: httpx.Request) -> httpx.Response:
        body = json.loads(request.content)
        requests.append(body)
        if request.url.path.endswith("/embeddings"):
            return _embeddings_response(body)
        if not queue:
            return httpx.Response(
                500, json={"error": {"message": "fake: no replies left"}}
            )
        reply = queue.pop(0)
        if isinstance(reply, int):
            return httpx.Response(
                reply, json={"error": {"message": f"fake error {reply}"}}
            )
        if callable(reply):
            reply = reply(body["messages"])
        prompt_tokens = _prompt_tokens(body["messages"])

        if isinstance(reply, dict):  # tool calls
            calls = [
                {
                    "id": f"call_{next(call_ids)}",
                    "type": "function",
                    "function": {
                        "name": c["name"],
                        "arguments": json.dumps(c["arguments"]),
                    },
                }
                for c in reply["tool_calls"]
            ]
            completion_tokens = sum(_tokens(c["function"]["arguments"]) for c in calls)
            message = {
                "role": "assistant",
                "content": reply.get("content"),
                "tool_calls": calls,
            }
            return _completion(
                body, message, "tool_calls", prompt_tokens, completion_tokens
            )

        text = reply
        completion_tokens = _tokens(text)
        max_tokens = body.get("max_tokens") or body.get("max_completion_tokens")
        finish = "stop"
        if max_tokens and completion_tokens > max_tokens:
            text, completion_tokens, finish = (
                text[: max_tokens * 4],
                max_tokens,
                "length",
            )
        if body.get("stream"):
            usage = {
                "prompt_tokens": prompt_tokens,
                "completion_tokens": completion_tokens,
                "total_tokens": prompt_tokens + completion_tokens,
            }
            return _stream(body["model"], text, finish, usage, body)
        message = {"role": "assistant", "content": text}
        return _completion(body, message, finish, prompt_tokens, completion_tokens)

    return handler, requests


def _completion(
    body: dict, message: dict, finish: str, prompt_tokens: int, completion_tokens: int
) -> httpx.Response:
    return httpx.Response(
        200,
        json={
            "id": "fake-1",
            "object": "chat.completion",
            "created": 0,
            "model": body["model"],
            "choices": [{"index": 0, "message": message, "finish_reason": finish}],
            "usage": {
                "prompt_tokens": prompt_tokens,
                "completion_tokens": completion_tokens,
                "total_tokens": prompt_tokens + completion_tokens,
            },
        },
    )


def fake_client(
    replies: list[Reply] | None = None, *, max_retries: int = 0
) -> openai.OpenAI:
    """An OpenAI client that answers chat requests with `replies`, one per
    request, and embeddings requests with toy vectors.

    The parsed JSON body of every request is kept in `client.fake_requests`.
    """
    handler, requests = _make_handler(replies)
    client = openai.OpenAI(
        base_url="https://fake-llm.local/v1",
        api_key="fake-key",
        max_retries=max_retries,
        http_client=httpx.Client(transport=httpx.MockTransport(handler)),
    )
    client.fake_requests = requests  # type: ignore[attr-defined]
    return client


def fake_async_client(
    replies: list[Reply] | None = None, *, max_retries: int = 0
) -> openai.AsyncOpenAI:
    """The same fake as fake_client, as an openai.AsyncOpenAI client."""
    handler, requests = _make_handler(replies)
    client = openai.AsyncOpenAI(
        base_url="https://fake-llm.local/v1",
        api_key="fake-key",
        max_retries=max_retries,
        http_client=httpx.AsyncClient(transport=httpx.MockTransport(handler)),
    )
    client.fake_requests = requests  # type: ignore[attr-defined]
    return client


def _stream(
    model: str, text: str, finish: str, usage: dict, body: dict
) -> httpx.Response:
    words = text.split(" ")
    pieces = [w + (" " if i < len(words) - 1 else "") for i, w in enumerate(words)]

    def chunk(delta: dict, finish_reason=None) -> dict:
        return {
            "id": "fake-1",
            "object": "chat.completion.chunk",
            "created": 0,
            "model": model,
            "choices": [{"index": 0, "delta": delta, "finish_reason": finish_reason}],
        }

    events = [chunk({"role": "assistant", "content": ""})]
    events += [chunk({"content": p}) for p in pieces]
    events.append(chunk({}, finish))
    if (body.get("stream_options") or {}).get("include_usage"):
        events.append(
            {
                "id": "fake-1",
                "object": "chat.completion.chunk",
                "created": 0,
                "model": model,
                "choices": [],
                "usage": usage,
            }
        )
    payload = "".join(f"data: {json.dumps(e)}\n\n" for e in events) + "data: [DONE]\n\n"
    return httpx.Response(
        200, content=payload.encode(), headers={"content-type": "text/event-stream"}
    )
