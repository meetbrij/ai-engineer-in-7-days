"""P04 - Stream and Collect  [Medium]  - SOLUTION

Original problem (not from LeetCode).

Stream an answer, report each piece as it arrives, and return a summary
when the stream ends:

    stream_answer(client, messages, *, model, on_piece=None) -> StreamResult

  - call client.chat.completions.create with stream=True and
    stream_options={"include_usage": True}
  - for every chunk with non-empty choices[0].delta.content: call
    on_piece(piece) (if given) and keep the piece
  - remember the finish_reason from the chunk that has one
  - the final chunk has usage (and an empty choices list)
  - return StreamResult(text=<all pieces joined>, pieces=<number of
    non-empty pieces>, finish_reason, input_tokens, output_tokens)
    (input/output tokens are 0 if the server sent no usage)

Concepts: streaming, iterating SDK chunks, callbacks, defensive checks
(chunks without choices or content).

Run the tests:
    uv run pytest day4_llms_and_prompting/solutions/p04_stream_collect.py
"""

import json
from collections.abc import Callable
from dataclasses import dataclass

import httpx
from openai import OpenAI


@dataclass
class StreamResult:
    text: str
    pieces: int
    finish_reason: str | None
    input_tokens: int
    output_tokens: int


def stream_answer(
    client: OpenAI,
    messages: list[dict],
    *,
    model: str,
    on_piece: Callable[[str], None] | None = None,
) -> StreamResult:
    stream = client.chat.completions.create(
        model=model,
        messages=messages,
        stream=True,
        stream_options={"include_usage": True},
    )
    parts: list[str] = []
    finish_reason = None
    input_tokens = output_tokens = 0
    for chunk in stream:
        if chunk.usage:  # final chunk: usage only, no choices
            input_tokens = chunk.usage.prompt_tokens
            output_tokens = chunk.usage.completion_tokens
        if not chunk.choices:
            continue
        choice = chunk.choices[0]
        if choice.finish_reason:
            finish_reason = choice.finish_reason
        piece = choice.delta.content
        if piece:
            parts.append(piece)
            if on_piece:
                on_piece(piece)
    return StreamResult(
        "".join(parts), len(parts), finish_reason, input_tokens, output_tokens
    )


# --- Tests: don't edit below this line ---------------------------------------


def sse_client(pieces, finish="stop", usage=(30, 9), sent=None) -> OpenAI:
    """A client whose fake server streams `pieces` as SSE chunks."""

    def transport(request: httpx.Request) -> httpx.Response:
        body = json.loads(request.content)
        if sent is not None:
            sent.append(body)

        def chunk(delta, finish_reason=None):
            return {
                "id": "c1",
                "object": "chat.completion.chunk",
                "created": 0,
                "model": body["model"],
                "choices": [
                    {"index": 0, "delta": delta, "finish_reason": finish_reason}
                ],
            }

        events = [chunk({"role": "assistant", "content": ""})]
        events += [chunk({"content": p}) for p in pieces]
        events.append(chunk({}, finish))
        if usage is not None:
            events.append(
                {
                    "id": "c1",
                    "object": "chat.completion.chunk",
                    "created": 0,
                    "model": body["model"],
                    "choices": [],
                    "usage": {
                        "prompt_tokens": usage[0],
                        "completion_tokens": usage[1],
                        "total_tokens": sum(usage),
                    },
                }
            )
        payload = (
            "".join(f"data: {json.dumps(e)}\n\n" for e in events) + "data: [DONE]\n\n"
        )
        return httpx.Response(
            200, content=payload.encode(), headers={"content-type": "text/event-stream"}
        )

    return OpenAI(
        base_url="https://fake.local/v1",
        api_key="test",
        max_retries=0,
        http_client=httpx.Client(transport=httpx.MockTransport(transport)),
    )


MESSAGES = [{"role": "user", "content": "Shipping time?"}]


def test_collects_text_and_usage():
    sent = []
    client = sse_client(["Standard ", "shipping ", "takes 3-5 days."], sent=sent)
    result = stream_answer(client, MESSAGES, model="m")
    assert result == StreamResult("Standard shipping takes 3-5 days.", 3, "stop", 30, 9)
    assert sent[0]["stream"] is True
    assert sent[0]["stream_options"] == {"include_usage": True}
    assert sent[0]["messages"] == MESSAGES


def test_callback_gets_each_piece_in_order():
    seen = []
    stream_answer(
        sse_client(["a", "b", "c"]), MESSAGES, model="m", on_piece=seen.append
    )
    assert seen == ["a", "b", "c"]


def test_truncated_stream_reports_length():
    result = stream_answer(
        sse_client(["The answer is"], finish="length"), MESSAGES, model="m"
    )
    assert result.finish_reason == "length"


def test_no_usage_sent():
    result = stream_answer(sse_client(["hi"], usage=None), MESSAGES, model="m")
    assert (result.input_tokens, result.output_tokens) == (0, 0)
    assert result.text == "hi"


def test_empty_stream():
    result = stream_answer(sse_client([]), MESSAGES, model="m")
    assert (result.text, result.pieces) == ("", 0)
