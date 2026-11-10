"""UI tests with Streamlit's AppTest: runs app.py headlessly, no browser needed."""

import json
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from copilot.config import Settings
from copilot.llm import LLM

APP = str(Path(__file__).parents[1] / "app.py")

TRIAGE = {
    "category": "billing",
    "priority": 1,
    "sentiment": "negative",
    "summary": "Customer charged twice.",
    "entities": ["A-9"],
    "needs_human": True,
}


@pytest.fixture
def app_with(fake_openai):
    """app_with(script) -> (AppTest, fake server). The app uses a real LLM
    object wired to the fake OpenAI server."""

    def factory(script):
        server, http_client = fake_openai(script)
        settings = Settings(_env_file=None, max_retries=0, model="test-model")
        at = AppTest.from_file(APP, default_timeout=10)
        at.session_state["llm"] = LLM(settings, http_client=http_client)
        return at.run(), server

    return factory


def test_starts_empty(app_with):
    at, _ = app_with([])
    assert not at.exception
    assert at.title[0].value == "🎧 Support Ticket Copilot"
    assert len(at.chat_message) == 0


def test_chat_round_trip(app_with):
    at, server = app_with(
        [{"stream": ["Refunds take ", "5-7 days."], "usage": (50, 8)}]
    )
    at.chat_input[0].set_value("How long do refunds take?").run()
    assert not at.exception
    assert [m.name for m in at.chat_message] == ["user", "assistant"]
    assert at.session_state["messages"][-1] == {
        "role": "assistant",
        "content": "Refunds take 5-7 days.",
    }
    calls = next(m for m in at.sidebar.metric if m.label == "LLM calls")
    assert calls.value == "1"
    assert server.requests[0]["stream"] is True


def test_chat_error_is_shown_and_history_rolled_back(app_with):
    at, _ = app_with([500])
    at.chat_input[0].set_value("hello").run()
    assert "HTTP 500" in at.error[0].value
    assert at.session_state["messages"] == []


def test_triage(app_with):
    at, _ = app_with([{"content": json.dumps(TRIAGE)}])
    at.text_area(key="ticket").input("I was charged twice for A-9!").run()
    next(b for b in at.button if b.label == "Triage").click().run()
    assert not at.exception
    assert at.success[0].value == "billing · priority 1"
    assert at.json[0].value is not None
    assert any("human" in w.value for w in at.warning)


def test_triage_needs_text(app_with):
    at, server = app_with([])
    next(b for b in at.button if b.label == "Triage").click().run()
    assert at.warning[0].value == "Paste a ticket first."
    assert server.requests == []
