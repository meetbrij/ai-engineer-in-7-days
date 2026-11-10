import json

import httpx
import pytest

from copilot.config import Settings
from copilot.llm import LLM, LLMError, TriageError
from copilot.models import TicketTriage
from copilot.prompts import CHAT_SYSTEM, REPAIR_PROMPT

GOOD_TRIAGE = {
    "category": "shipping",
    "priority": 2,
    "sentiment": "negative",
    "summary": "Parcel for order B-77 has not arrived after 10 days.",
    "entities": ["B-77"],
    "needs_human": False,
}


@pytest.fixture
def settings() -> Settings:
    return Settings(_env_file=None, max_retries=0, model="test-model", temperature=0.3)


def make_llm(fake_openai, settings, script):
    server, http_client = fake_openai(script)
    return server, LLM(settings, http_client=http_client)


def test_stream_reply_yields_pieces_and_tracks_usage(fake_openai, settings):
    server, llm = make_llm(
        fake_openai,
        settings,
        [{"stream": ["Refunds ", "take 5-7 ", "days."], "usage": (40, 6)}],
    )
    history = [{"role": "user", "content": "How long do refunds take?"}]
    pieces = list(llm.stream_reply(history))
    assert pieces == ["Refunds ", "take 5-7 ", "days."]
    assert (llm.tracker.calls, llm.tracker.input_tokens, llm.tracker.output_tokens) == (
        1,
        40,
        6,
    )

    sent = server.requests[0]
    assert sent["stream"] is True
    assert sent["stream_options"] == {"include_usage": True}
    assert sent["model"] == "test-model"
    assert sent["temperature"] == 0.3
    assert sent["messages"][0] == {"role": "system", "content": CHAT_SYSTEM}
    assert sent["messages"][-1] == history[0]


def test_stream_reply_is_lazy(fake_openai, settings):
    server, llm = make_llm(fake_openai, settings, [{"stream": ["a"]}])
    replies = llm.stream_reply([{"role": "user", "content": "hi"}])
    assert server.requests == []  # nothing sent until we iterate
    assert "".join(replies) == "a"


@pytest.mark.parametrize(
    ("failure", "message"),
    [
        (httpx.ConnectTimeout("slow"), "took too long"),
        (
            httpx.ConnectError("refused"),
            "Can't reach the model at http://localhost:11434/v1",
        ),
        (401, "Check COPILOT_API_KEY"),
        (429, "Too many requests"),
        (500, "HTTP 500"),
    ],
)
def test_stream_errors_are_friendly(fake_openai, settings, failure, message):
    _, llm = make_llm(fake_openai, settings, [failure])
    with pytest.raises(LLMError, match=message) as info:
        list(llm.stream_reply([{"role": "user", "content": "hi"}]))
    assert info.value.__cause__ is not None


def test_triage_success(fake_openai, settings):
    server, llm = make_llm(
        fake_openai,
        settings,
        [{"content": json.dumps(GOOD_TRIAGE), "usage": (300, 60)}],
    )
    result = llm.triage("Where is my parcel? Order B-77, 10 days late.")
    assert result == TicketTriage(**GOOD_TRIAGE)
    sent = server.requests[0]
    assert sent["temperature"] == 0
    assert sent["response_format"]["type"] == "json_schema"
    assert sent["response_format"]["json_schema"]["name"] == "TicketTriage"
    assert "properties" in sent["response_format"]["json_schema"]["schema"]
    assert "<ticket>" in sent["messages"][-1]["content"]
    assert llm.tracker.calls == 1


def test_triage_repairs_once(fake_openai, settings):
    bad = json.dumps({**GOOD_TRIAGE, "priority": 9})
    server, llm = make_llm(
        fake_openai,
        settings,
        [{"content": bad}, {"content": json.dumps(GOOD_TRIAGE)}],
    )
    assert llm.triage("late parcel").priority == 2
    second = server.requests[1]["messages"]
    assert second[-2] == {"role": "assistant", "content": bad}
    assert second[-1]["role"] == "user"
    assert second[-1]["content"].startswith(REPAIR_PROMPT.split("{errors}")[0])
    assert "priority" in second[-1]["content"]
    assert llm.tracker.calls == 2


def test_triage_gives_up(fake_openai, settings):
    _, llm = make_llm(
        fake_openai, settings, [{"content": "not json"}, {"content": "{}"}]
    )
    with pytest.raises(TriageError):
        llm.triage("late parcel")


def test_triage_sdk_error(fake_openai, settings):
    _, llm = make_llm(fake_openai, settings, [503])
    with pytest.raises(LLMError, match="HTTP 503"):
        llm.triage("late parcel")


def test_settings_from_env(monkeypatch):
    monkeypatch.setenv("COPILOT_MODEL", "gpt-something")
    monkeypatch.setenv("COPILOT_PRICE_OUT_PER_M", "2.5")
    s = Settings(_env_file=None)
    assert (s.model, s.price_out_per_m) == ("gpt-something", 2.5)
    assert s.api_key.get_secret_value() == "ollama"
