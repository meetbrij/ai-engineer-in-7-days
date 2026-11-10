"""P03 - An ask() Wrapper  [Easy]  - SOLUTION

Original problem (not from LeetCode).

Wrap one chat-completion call in a small, safe function:

    ask(client, question, *, model, system=None,
        temperature=0.0, max_tokens=256) -> Answer

  - messages: an optional system message, then the user question
  - pass model, temperature and max_tokens to client.chat.completions.create
  - finish_reason "length"           -> raise TruncatedError (the answer is cut off)
  - empty or missing content         -> raise EmptyAnswerError
  - otherwise return Answer(text=<content stripped>, input_tokens, output_tokens,
    model=<the model name the response reports>)

`client` is an openai.OpenAI client. The tests point it at a fake server and
check exactly what you sent.

Concepts: the OpenAI SDK, the messages format, finish_reason, usage,
dataclasses, custom exceptions.

Run the tests:
    uv run pytest day4_llms_and_prompting/solutions/p03_ask.py
"""

import json
from dataclasses import dataclass

import httpx
import pytest
from openai import OpenAI


class TruncatedError(Exception):
    pass


class EmptyAnswerError(Exception):
    pass


@dataclass
class Answer:
    text: str
    input_tokens: int
    output_tokens: int
    model: str


def ask(
    client: OpenAI,
    question: str,
    *,
    model: str,
    system: str | None = None,
    temperature: float = 0.0,
    max_tokens: int = 256,
) -> Answer:
    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": question})

    response = client.chat.completions.create(
        model=model, messages=messages, temperature=temperature, max_tokens=max_tokens
    )
    choice = response.choices[0]
    if choice.finish_reason == "length":
        raise TruncatedError(f"answer cut off at max_tokens={max_tokens}")
    text = (choice.message.content or "").strip()
    if not text:
        raise EmptyAnswerError("the model returned no text")
    return Answer(
        text=text,
        input_tokens=response.usage.prompt_tokens,
        output_tokens=response.usage.completion_tokens,
        model=response.model,
    )


# --- Tests: don't edit below this line ---------------------------------------


def fake_client(handler) -> OpenAI:
    """An OpenAI client whose requests go to handler(body) -> httpx.Response."""

    def transport(request: httpx.Request) -> httpx.Response:
        return handler(json.loads(request.content))

    return OpenAI(
        base_url="https://fake.local/v1",
        api_key="test",
        max_retries=0,
        http_client=httpx.Client(transport=httpx.MockTransport(transport)),
    )


def completion(content, finish_reason="stop", usage=(10, 5), model="m"):
    return httpx.Response(
        200,
        json={
            "id": "c1",
            "object": "chat.completion",
            "created": 0,
            "model": model,
            "choices": [
                {
                    "index": 0,
                    "message": {"role": "assistant", "content": content},
                    "finish_reason": finish_reason,
                }
            ],
            "usage": {
                "prompt_tokens": usage[0],
                "completion_tokens": usage[1],
                "total_tokens": sum(usage),
            },
        },
    )


def error(status):
    return httpx.Response(status, json={"error": {"message": f"fake {status}"}})


def test_basic_call():
    sent = []

    def handler(body):
        sent.append(body)
        return completion("  Paris.  ", usage=(21, 2), model="tiny-model-001")

    answer = ask(fake_client(handler), "Capital of France?", model="tiny-model")
    assert answer == Answer("Paris.", 21, 2, "tiny-model-001")
    assert sent[0]["messages"] == [{"role": "user", "content": "Capital of France?"}]
    assert (sent[0]["model"], sent[0]["temperature"], sent[0]["max_tokens"]) == (
        "tiny-model",
        0.0,
        256,
    )


def test_system_prompt_and_params():
    sent = []

    def handler(body):
        sent.append(body)
        return completion("ok")

    ask(
        fake_client(handler),
        "Summarise this",
        model="m",
        system="Be brief.",
        temperature=0.7,
        max_tokens=50,
    )
    assert sent[0]["messages"][0] == {"role": "system", "content": "Be brief."}
    assert (sent[0]["temperature"], sent[0]["max_tokens"]) == (0.7, 50)


def test_truncated():
    client = fake_client(lambda body: completion("The answer is long and", "length"))
    with pytest.raises(TruncatedError):
        ask(client, "Explain everything", model="m")


@pytest.mark.parametrize("content", ["", "   ", None])
def test_empty(content):
    with pytest.raises(EmptyAnswerError):
        ask(fake_client(lambda body: completion(content)), "Hi", model="m")
