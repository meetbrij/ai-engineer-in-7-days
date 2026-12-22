"""Offline tests: a fake OpenAI-compatible server behind httpx.MockTransport."""

import json
import logging

import httpx
import openai
import pytest
from fastapi.testclient import TestClient

from support_service.config import Settings
from support_service.guards import redact, restore
from support_service.main import create_app


class FakeModel:
    def __init__(
        self, reply="Refunds take 5 business days.", status=200, models_up=True
    ):
        self.reply = reply
        self.status = status
        self.models_up = models_up
        self.requests: list[dict] = []

    def __call__(self, request: httpx.Request) -> httpx.Response:
        if request.url.path.endswith("/models"):
            if not self.models_up:
                return httpx.Response(503, json={"error": {"message": "down"}})
            return httpx.Response(200, json={"object": "list", "data": []})
        body = json.loads(request.content)
        self.requests.append(body)
        if self.status != 200:
            return httpx.Response(
                self.status, json={"error": {"message": "fake error"}}
            )
        reply = self.reply(body) if callable(self.reply) else self.reply
        return httpx.Response(
            200,
            json={
                "id": "c1",
                "object": "chat.completion",
                "created": 0,
                "model": body["model"],
                "choices": [
                    {
                        "index": 0,
                        "message": {"role": "assistant", "content": reply},
                        "finish_reason": "stop",
                    }
                ],
                "usage": {
                    "prompt_tokens": 40,
                    "completion_tokens": 10,
                    "total_tokens": 50,
                },
            },
        )


def make_client(model: FakeModel, **overrides) -> TestClient:
    # a fresh handler, so it writes to the stdout pytest is capturing right now
    logging.getLogger("support_service").handlers.clear()
    settings = Settings(model="test-model", max_retries=0, **overrides)
    llm = openai.AsyncOpenAI(
        base_url="https://fake.local/v1",
        api_key="x",
        max_retries=0,
        http_client=httpx.AsyncClient(transport=httpx.MockTransport(model)),
    )
    return TestClient(create_app(settings, llm))


def test_health_version_ready():
    client = make_client(FakeModel())
    assert client.get("/health").json() == {"status": "ok"}
    assert client.get("/version").json()["model"] == "test-model"
    assert client.get("/ready").json() == {
        "ready": True,
        "checks": {"model_endpoint": "ok"},
    }


def test_not_ready_when_model_down_but_still_alive():
    client = make_client(FakeModel(models_up=False))
    assert client.get("/ready").status_code == 503
    assert client.get("/health").status_code == 200


def test_ask():
    model = FakeModel()
    client = make_client(model)
    response = client.post(
        "/ask",
        json={"question": "How long do refunds take?"},
        headers={"x-request-id": "r-1"},
    )
    assert response.status_code == 200
    assert response.headers["x-request-id"] == "r-1"
    assert response.json() == {
        "answer": "Refunds take 5 business days.",
        "request_id": "r-1",
        "model": "test-model",
        "input_tokens": 40,
        "output_tokens": 10,
    }
    assert model.requests[0]["messages"][1]["content"] == "How long do refunds take?"


def test_pii_never_reaches_the_model_and_comes_back():
    model = FakeModel(reply=lambda body: "We'll email [EMAIL_1] soon.")
    client = make_client(model)
    response = client.post("/ask", json={"question": "I'm asha@example.com, refund?"})
    assert model.requests[0]["messages"][1]["content"] == "I'm [EMAIL_1], refund?"
    assert response.json()["answer"] == "We'll email asha@example.com soon."


def test_logs_are_json_without_pii(capsys):
    client = make_client(FakeModel())
    client.post(
        "/ask",
        json={"question": "Call me on +91 98765 43210"},
        headers={"x-request-id": "r-9"},
    )
    lines = [json.loads(line) for line in capsys.readouterr().out.splitlines()]
    assert {line["message"] for line in lines} >= {
        "pii redacted",
        "llm call",
        "request",
    }
    assert all(line["request_id"] == "r-9" for line in lines)
    assert "98765" not in json.dumps(lines)
    llm_line = next(line for line in lines if line["message"] == "llm call")
    assert (llm_line["tokens_in"], llm_line["tokens_out"]) == (40, 10)


def test_question_too_long():
    client = make_client(FakeModel(), max_question_chars=10)
    assert client.post("/ask", json={"question": "x" * 11}).status_code == 413


def test_empty_question():
    assert (
        make_client(FakeModel()).post("/ask", json={"question": ""}).status_code == 422
    )


def test_rate_limit():
    client = make_client(FakeModel(), requests_per_minute=2)
    codes = [
        client.post(
            "/ask", json={"question": "hi"}, headers={"x-user-id": "u1"}
        ).status_code
        for _ in range(3)
    ]
    assert codes == [200, 200, 429]
    other = client.post("/ask", json={"question": "hi"}, headers={"x-user-id": "u2"})
    assert other.status_code == 200


def test_daily_budget():
    client = make_client(FakeModel(), daily_token_budget=60)
    assert client.post("/ask", json={"question": "hi"}).status_code == 200  # 50 tokens
    assert client.post("/ask", json={"question": "hi"}).status_code == 200  # 100 now
    response = client.post("/ask", json={"question": "hi"})
    assert response.status_code == 429
    assert response.json()["detail"] == "daily token budget used up"
    assert "retry-after" in response.headers


def test_model_error_is_502():
    response = make_client(FakeModel(status=500)).post("/ask", json={"question": "hi"})
    assert response.status_code == 502
    assert "unavailable" in response.json()["detail"]


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("mail a.b@c.io now", "mail [EMAIL_1] now"),
        ("order ORD-48213", "order ORD-48213"),
        ("ring (020) 7946-0958", "ring [PHONE_1]"),
    ],
)
def test_redact(text, expected):
    redacted, mapping = redact(text)
    assert redacted == expected
    assert restore(redacted, mapping) == text
