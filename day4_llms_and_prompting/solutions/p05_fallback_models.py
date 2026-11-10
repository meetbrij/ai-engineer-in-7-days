"""P05 - Fallback Between Models  [Medium]  - SOLUTION

Original problem (not from LeetCode).

Providers have outages and rate limits. Production apps keep a ranked list of
models and fall back down the list.

    complete_with_fallback(client, messages, models) -> (text, model_used)

Try each model in order with client.chat.completions.create(model=..., messages=...):
  - success                             -> return (content, model)
  - a "try the next model" error        -> record it and continue:
        openai.RateLimitError, openai.InternalServerError (5xx),
        openai.APIConnectionError (includes timeouts),
        openai.NotFoundError (that model doesn't exist here)
  - any other openai.APIStatusError (400 bad request, 401 bad key...) -> re-raise
    immediately: the next model would fail the same way
If every model fails, raise AllModelsFailedError whose .attempts is a list of
(model, exception class name) in order, e.g.
    [("big-model", "RateLimitError"), ("small-model", "InternalServerError")]

Log each fallback with logger.warning("model %s failed (%s), trying next", model, name).
(The SDK's own retries are off in the tests: max_retries=0.)

Concepts: SDK exception hierarchy, retryable vs non-retryable, logging.

Run the tests:
    uv run pytest day4_llms_and_prompting/solutions/p05_fallback_models.py
"""

import json
import logging

import httpx
import openai
import pytest
from openai import OpenAI

logger = logging.getLogger("fallback")


class AllModelsFailedError(Exception):
    def __init__(self, attempts: list[tuple[str, str]]):
        super().__init__(f"all models failed: {attempts}")
        self.attempts = attempts


FALLBACK_ERRORS = (
    openai.RateLimitError,
    openai.InternalServerError,
    openai.APIConnectionError,
    openai.NotFoundError,
)


def complete_with_fallback(
    client: OpenAI, messages: list[dict], models: list[str]
) -> tuple[str, str]:
    attempts: list[tuple[str, str]] = []
    for model in models:
        try:
            response = client.chat.completions.create(model=model, messages=messages)
        except FALLBACK_ERRORS as exc:
            name = type(exc).__name__
            logger.warning("model %s failed (%s), trying next", model, name)
            attempts.append((model, name))
            continue
        # other errors (400, 401, ...) propagate: the next model would fail too
        return response.choices[0].message.content or "", model
    raise AllModelsFailedError(attempts)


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


MESSAGES = [{"role": "user", "content": "hi"}]


def by_model(outcomes: dict, sent: list):
    """Fake server: answer depends on the requested model."""

    def handler(body):
        sent.append(body["model"])
        outcome = outcomes[body["model"]]
        if isinstance(outcome, Exception):
            raise outcome
        if isinstance(outcome, int):
            return error(outcome)
        return completion(outcome, model=body["model"])

    return handler


def test_first_model_works():
    sent = []
    client = fake_client(by_model({"big": "Hello from big", "small": "x"}, sent))
    assert complete_with_fallback(client, MESSAGES, ["big", "small"]) == (
        "Hello from big",
        "big",
    )
    assert sent == ["big"]


@pytest.mark.parametrize(
    ("failure", "name"),
    [
        (429, "RateLimitError"),
        (500, "InternalServerError"),
        (503, "InternalServerError"),
        (404, "NotFoundError"),
        (httpx.ConnectTimeout("slow"), "APITimeoutError"),
        (httpx.ConnectError("down"), "APIConnectionError"),
    ],
)
def test_falls_back(failure, name, caplog):
    sent = []
    client = fake_client(by_model({"big": failure, "small": "Hi from small"}, sent))
    with caplog.at_level(logging.WARNING, logger="fallback"):
        text, used = complete_with_fallback(client, MESSAGES, ["big", "small"])
    assert (text, used) == ("Hi from small", "small")
    assert sent == ["big", "small"]
    assert f"model big failed ({name}), trying next" in caplog.text


@pytest.mark.parametrize("status", [400, 401])
def test_non_retryable_errors_are_raised(status):
    sent = []
    client = fake_client(by_model({"big": status, "small": "unused"}, sent))
    with pytest.raises(openai.APIStatusError):
        complete_with_fallback(client, MESSAGES, ["big", "small"])
    assert sent == ["big"]


def test_all_fail():
    sent = []
    client = fake_client(by_model({"a": 429, "b": 502, "c": 404}, sent))
    with pytest.raises(AllModelsFailedError) as info:
        complete_with_fallback(client, MESSAGES, ["a", "b", "c"])
    assert info.value.attempts == [
        ("a", "RateLimitError"),
        ("b", "InternalServerError"),
        ("c", "NotFoundError"),
    ]
