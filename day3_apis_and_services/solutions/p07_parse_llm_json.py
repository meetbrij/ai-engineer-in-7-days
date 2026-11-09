"""P07 - Parse JSON from an LLM Reply  [Medium]  - SOLUTION

Original problem (not from LeetCode).

You asked an LLM to triage a support ticket "as JSON". LLMs often wrap the
JSON in prose or markdown fences, so you get replies like:

    Sure! Here's the triage:
    ```json
    {"category": "billing", "priority": 2, "summary": "Double charge"}
    ```
    Let me know if you need anything else.

Write parse_triage(reply) -> tuple[TicketTriage | None, list[str]]:

  1. Extract the JSON text:
     - if the reply contains a ``` fenced block (optionally ```json), use
       the content of the FIRST fenced block
     - otherwise use the text from the first "{" to the last "}"
     - if neither exists -> (None, ["no JSON found"])
  2. Parse and validate with TicketTriage.model_validate_json(...).
  3. On success -> (model, []).
     On failure -> (None, errors) where errors is a list of strings, one per
     problem, formatted "<location>: <message>" (location parts joined with ".",
     or "json" for invalid JSON).
     For a ValidationError, use exc.errors(). For invalid JSON, pydantic also
     raises ValidationError, with error type "json_invalid" and an empty loc,
     so treat an empty loc as "json".

TicketTriage (given below):
    category  one of "billing", "bug", "account", "other"
    priority  int 1..5
    summary   str, 1..120 characters
    tags      list[str], default []

On Day 4, these error strings get sent back to the LLM so it can fix its answer.

Concepts: string searching (find/rfind, split), Pydantic validation,
ValidationError.errors(), returning errors as data instead of raising.

Run the tests:
    uv run pytest day3_apis_and_services/solutions/p07_parse_llm_json.py
"""

from typing import Literal

import pytest
from pydantic import BaseModel, Field, ValidationError


class TicketTriage(BaseModel):
    category: Literal["billing", "bug", "account", "other"]
    priority: int = Field(ge=1, le=5)
    summary: str = Field(min_length=1, max_length=120)
    tags: list[str] = []


def _extract_json(reply: str) -> str | None:
    if "```" in reply:
        after_open = reply.split("```", 1)[1]  # text after the first fence
        if after_open.startswith("json"):
            after_open = after_open[len("json") :]
        return after_open.split("```", 1)[0].strip()  # up to the closing fence
    start, end = reply.find("{"), reply.rfind("}")
    if start == -1 or end < start:
        return None
    return reply[start : end + 1]


def parse_triage(reply: str) -> tuple[TicketTriage | None, list[str]]:
    text = _extract_json(reply)
    if text is None:
        return None, ["no JSON found"]
    try:
        return TicketTriage.model_validate_json(text), []
    except ValidationError as exc:
        errors = []
        for err in exc.errors():
            location = ".".join(str(part) for part in err["loc"]) or "json"
            errors.append(f"{location}: {err['msg']}")
        return None, errors


# --- Tests: don't edit below this line ---------------------------------------

GOOD = (
    '{"category": "billing", "priority": 2, '
    '"summary": "Double charge", "tags": ["refund"]}'
)


@pytest.mark.parametrize(
    "reply",
    [
        GOOD,
        f"Sure! Here's the triage:\n```json\n{GOOD}\n```\nLet me know!",
        f"```\n{GOOD}\n```",
        f"The answer is {GOOD} - hope that helps.",
    ],
)
def test_extracts_and_validates(reply):
    triage, errors = parse_triage(reply)
    assert errors == []
    assert triage == TicketTriage(
        category="billing", priority=2, summary="Double charge", tags=["refund"]
    )


def test_tags_default():
    triage, _ = parse_triage('{"category": "bug", "priority": 1, "summary": "Crash"}')
    assert triage.tags == []


def test_no_json():
    assert parse_triage("I'm not sure, can you clarify?") == (None, ["no JSON found"])


def test_validation_errors_are_reported():
    reply = '{"category": "refund", "priority": 9, "summary": ""}'
    triage, errors = parse_triage(reply)
    assert triage is None
    assert len(errors) == 3
    assert errors[0].startswith("category: Input should be")
    assert errors[1] == "priority: Input should be less than or equal to 5"
    assert errors[2].startswith("summary: String should have at least 1 character")


def test_invalid_json_is_reported():
    triage, errors = parse_triage('```json\n{"category": "bug", "priority": 2,}\n```')
    assert triage is None
    assert len(errors) == 1
    assert errors[0].startswith("json: Invalid JSON")


def test_nested_location():
    triage, errors = parse_triage(
        '{"category": "bug", "priority": 2, "summary": "x", "tags": ["ok", 7]}'
    )
    assert errors == ["tags.1: Input should be a valid string"]
