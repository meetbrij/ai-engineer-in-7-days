"""A scripted fake LLM for the Day 4 README snippets.

Copy this file into playground/ once:

    cp day4_llms_and_prompting/fake_llm.py playground/

Then in a snippet:

    from fake_llm import fake_client
    client = fake_client(["Paris."])          # replies, used in order
    # client = OpenAI(base_url=..., api_key=...)   # <- the real thing

`fake_client` returns a real `openai.OpenAI` client whose HTTP traffic goes
to a function in this file instead of the network (httpx.MockTransport, from
Day 3). Everything else (the SDK, the response objects, streaming) is real.

A reply can be:
  - a string: the assistant's answer
  - a callable(messages) -> str: compute the answer from the request
  - an int: an HTTP error status, e.g. 429 or 500

Usage numbers are estimated as about 4 characters per token, so they're
deterministic but not exact.
"""

import json
from collections.abc import Callable

import httpx
import openai

Reply = str | int | Callable[[list[dict]], str]


def _tokens(text: str) -> int:
    return max(1, len(text) // 4)


def _prompt_tokens(messages: list[dict]) -> int:
    return sum(_tokens(m.get("content") or "") + 4 for m in messages)


def fake_client(replies: list[Reply], *, max_retries: int = 0) -> openai.OpenAI:
    """An OpenAI client that answers with `replies`, one per request.

    The parsed JSON body of every request is kept in `client.fake_requests`.
    """
    queue = list(replies)
    requests: list[dict] = []

    def handler(request: httpx.Request) -> httpx.Response:
        body = json.loads(request.content)
        requests.append(body)
        if not queue:
            return httpx.Response(
                500, json={"error": {"message": "fake: no replies left"}}
            )
        reply = queue.pop(0)
        if isinstance(reply, int):
            return httpx.Response(
                reply, json={"error": {"message": f"fake error {reply}"}}
            )
        text = reply(body["messages"]) if callable(reply) else reply

        prompt_tokens = _prompt_tokens(body["messages"])
        completion_tokens = _tokens(text)
        max_tokens = body.get("max_tokens") or body.get("max_completion_tokens")
        finish = "stop"
        if max_tokens and completion_tokens > max_tokens:
            text, completion_tokens, finish = (
                text[: max_tokens * 4],
                max_tokens,
                "length",
            )
        usage = {
            "prompt_tokens": prompt_tokens,
            "completion_tokens": completion_tokens,
            "total_tokens": prompt_tokens + completion_tokens,
        }
        if body.get("stream"):
            return _stream(body["model"], text, finish, usage, body)
        return httpx.Response(
            200,
            json={
                "id": "fake-1",
                "object": "chat.completion",
                "created": 0,
                "model": body["model"],
                "choices": [
                    {
                        "index": 0,
                        "message": {"role": "assistant", "content": text},
                        "finish_reason": finish,
                    }
                ],
                "usage": usage,
            },
        )

    client = openai.OpenAI(
        base_url="https://fake-llm.local/v1",
        api_key="fake-key",
        max_retries=max_retries,
        http_client=httpx.Client(transport=httpx.MockTransport(handler)),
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
