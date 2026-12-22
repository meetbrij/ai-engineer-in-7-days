"""P08 - A LangGraph Ticket Workflow  [Medium]

Original problem (not from LeetCode).

Build a support-ticket workflow as a LangGraph graph, with a branch, a
retry loop and a human approval step. The "LLM" steps are passed in as
plain functions, so the graph's logic can be tested on its own.

    app = build_app(classify, draft, checkpointer=InMemorySaver())
    app.invoke({"text": "I want a refund", "log": []}, config)

classify(text) -> str is the category; draft(text, category) -> str is a
reply draft. State (TicketState): text, category, draft, attempts, status,
log (a list that ACCUMULATES: use Annotated[list[str], operator.add]).

Nodes and what each adds to the log:
  - "classify": sets category, attempts 0.         log: "classify:<category>"
  - "draft":    sets draft = draft(text, category), attempts + 1.  log: "draft"
  - "check":    a draft is valid if it's non-empty after strip() and at
                most MAX_DRAFT_CHARS (300) characters.  log: "check:ok" or
                "check:bad"
  - "approve":  value = interrupt({"draft": draft, "category": category});
                status "approved" if value == "approve" else "rejected".
                log: "approve:<status>"
  - "send":     status "sent".                     log: "send"
  - "escalate": status "escalated".                log: "escalate"

Edges:
  START -> classify -> draft -> check
  check: invalid and attempts < MAX_ATTEMPTS (3) -> draft  (retry)
         invalid and attempts >= MAX_ATTEMPTS    -> escalate
         valid and category == "refund"          -> approve
         valid otherwise                         -> send
  approve: approved -> send, rejected -> END
  send -> END, escalate -> END

build_app(classify, draft, checkpointer=None) returns the COMPILED graph.

Concepts: StateGraph, reducers, conditional edges, interrupt / Command.

Run the tests:
    uv run pytest day6_agents_and_mcp/practice/p08_langgraph_ticket_flow.py
"""

import operator
from collections.abc import Callable
from typing import Annotated, TypedDict

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt

MAX_ATTEMPTS = 3
MAX_DRAFT_CHARS = 300


class TicketState(TypedDict, total=False):
    text: str
    category: str
    draft: str
    attempts: int
    status: str
    log: Annotated[list[str], operator.add]


def build_app(
    classify: Callable[[str], str],
    draft: Callable[[str, str], str],
    checkpointer=None,
):
    raise NotImplementedError


# --- Tests: don't edit below this line ---------------------------------------


def drafts(*texts):
    it = iter(texts)
    return lambda text, category: next(it)


def by_keyword(text):
    return "refund" if "refund" in text.lower() else "question"


def config(thread="t1"):
    return {"configurable": {"thread_id": thread}}


def test_question_is_sent():
    app = build_app(by_keyword, drafts("Delivery takes 3 days."))
    result = app.invoke({"text": "How long is delivery?", "log": []})
    assert result["status"] == "sent"
    assert result["log"] == ["classify:question", "draft", "check:ok", "send"]
    assert result["attempts"] == 1


def test_retry_then_ok():
    app = build_app(by_keyword, drafts("", "x" * 301, "Fine."))
    result = app.invoke({"text": "Hi", "log": []})
    assert result["log"] == [
        "classify:question",
        "draft",
        "check:bad",
        "draft",
        "check:bad",
        "draft",
        "check:ok",
        "send",
    ]
    assert result["draft"] == "Fine."
    assert result["attempts"] == 3


def test_escalate_after_max_attempts():
    app = build_app(by_keyword, drafts("", " ", "   "))
    result = app.invoke({"text": "Hi", "log": []})
    assert result["status"] == "escalated"
    assert result["log"][-2:] == ["check:bad", "escalate"]
    assert result["log"].count("draft") == MAX_ATTEMPTS


def test_draft_receives_text_and_category():
    seen = []

    def draft(text, category):
        seen.append((text, category))
        return "ok"

    build_app(by_keyword, draft).invoke({"text": "Where is it?", "log": []})
    assert seen == [("Where is it?", "question")]


def test_refund_waits_for_approval_then_sends():
    app = build_app(by_keyword, drafts("Refund of 20 approved."), InMemorySaver())
    paused = app.invoke({"text": "I want a refund", "log": []}, config())
    assert paused["__interrupt__"][0].value == {
        "draft": "Refund of 20 approved.",
        "category": "refund",
    }
    assert "status" not in paused
    assert app.get_state(config()).next == ("approve",)

    result = app.invoke(Command(resume="approve"), config())
    assert result["status"] == "sent"
    assert result["log"][-2:] == ["approve:approved", "send"]


def test_refund_rejected():
    app = build_app(by_keyword, drafts("Refund?"), InMemorySaver())
    app.invoke({"text": "refund please", "log": []}, config("t2"))
    result = app.invoke(Command(resume="no way"), config("t2"))
    assert result["status"] == "rejected"
    assert result["log"][-1] == "approve:rejected"
