"""P08 - Structured Extraction with Repair  [Medium]  - SOLUTION

Original problem (not from LeetCode).

Extract invoice fields from an email into a validated Invoice (given below).

extract_invoice(client, email, *, model, max_repairs=1) -> Invoice

  1. messages = [system SYSTEM_PROMPT, user "<email>\n{email}\n</email>"]
  2. call client.chat.completions.create with temperature=0 and
       response_format={"type": "json_schema",
                        "json_schema": {"name": "Invoice",
                                        "schema": Invoice.model_json_schema()}}
  3. validate the reply with Invoice.model_validate_json(content)
  4. if invalid and repairs remain: append
        {"role": "assistant", "content": <the bad reply>}
        {"role": "user", "content": REPAIR_PROMPT.format(errors=<error lines>)}
     where error lines are "- <loc joined by '.', or 'json'>: <msg>", one per
     error, joined by "\n"; then call again
  5. still invalid after max_repairs repairs -> raise ExtractionError whose
     .errors is the list of error lines from the LAST attempt

Concepts: JSON-schema structured output, Pydantic validation, feeding
errors back to the model, bounded retries.

Run the tests:
    uv run pytest day4_llms_and_prompting/solutions/p08_extract_with_repair.py
"""

import json
from typing import Literal

import httpx
import pytest
from openai import OpenAI
from pydantic import BaseModel, Field, ValidationError


class Invoice(BaseModel):
    vendor: str
    invoice_number: str
    total: float = Field(ge=0)
    currency: Literal["USD", "EUR", "INR", "GBP"]
    due_date: str = Field(pattern=r"^\d{4}-\d{2}-\d{2}$", description="YYYY-MM-DD")


class ExtractionError(Exception):
    def __init__(self, errors: list[str]):
        super().__init__("could not extract a valid invoice:\n" + "\n".join(errors))
        self.errors = errors


SYSTEM_PROMPT = (
    "Extract the invoice fields from the email in <email> tags. Reply with JSON."
)
REPAIR_PROMPT = (
    "That reply was invalid:\n{errors}\nReply again with corrected JSON only."
)


def _error_lines(exc: ValidationError) -> list[str]:
    return [
        f"- {'.'.join(str(part) for part in e['loc']) or 'json'}: {e['msg']}"
        for e in exc.errors()
    ]


def extract_invoice(
    client: OpenAI, email: str, *, model: str, max_repairs: int = 1
) -> Invoice:
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": f"<email>\n{email}\n</email>"},
    ]
    response_format = {
        "type": "json_schema",
        "json_schema": {"name": "Invoice", "schema": Invoice.model_json_schema()},
    }
    errors: list[str] = []
    for _ in range(max_repairs + 1):
        response = client.chat.completions.create(
            model=model,
            messages=messages,
            temperature=0,
            response_format=response_format,
        )
        reply = response.choices[0].message.content or ""
        try:
            return Invoice.model_validate_json(reply)
        except ValidationError as exc:
            errors = _error_lines(exc)
            messages = [
                *messages,
                {"role": "assistant", "content": reply},
                {
                    "role": "user",
                    "content": REPAIR_PROMPT.format(errors="\n".join(errors)),
                },
            ]
    raise ExtractionError(errors)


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


GOOD = {
    "vendor": "Acme Corp",
    "invoice_number": "INV-2207",
    "total": 1240.5,
    "currency": "EUR",
    "due_date": "2026-03-15",
}
EMAIL = "Invoice INV-2207 from Acme Corp: €1,240.50 due 15 March 2026."


def scripted(replies, sent):
    queue = list(replies)

    def handler(body):
        sent.append(body)
        return completion(queue.pop(0))

    return fake_client(handler)


def test_success_first_try():
    sent = []
    invoice = extract_invoice(scripted([json.dumps(GOOD)], sent), EMAIL, model="m")
    assert invoice == Invoice(**GOOD)
    body = sent[0]
    assert body["temperature"] == 0
    assert body["response_format"]["type"] == "json_schema"
    assert body["response_format"]["json_schema"]["name"] == "Invoice"
    assert (
        body["response_format"]["json_schema"]["schema"] == Invoice.model_json_schema()
    )
    assert body["messages"][1]["content"] == f"<email>\n{EMAIL}\n</email>"


def test_repairs_once():
    sent = []
    bad = json.dumps({**GOOD, "currency": "euro", "due_date": "15/03/2026"})
    invoice = extract_invoice(scripted([bad, json.dumps(GOOD)], sent), EMAIL, model="m")
    assert invoice.currency == "EUR"
    assert len(sent) == 2
    second = sent[1]["messages"]
    assert second[-2] == {"role": "assistant", "content": bad}
    repair = second[-1]["content"]
    assert repair.startswith("That reply was invalid:\n- currency:")
    assert "- due_date:" in repair
    assert repair.endswith("Reply again with corrected JSON only.")


def test_broken_json_is_reported_as_json():
    sent = []
    invoice = extract_invoice(
        scripted(["Sure! {not json", json.dumps(GOOD)], sent), EMAIL, model="m"
    )
    assert invoice.vendor == "Acme Corp"
    assert "- json: Invalid JSON" in sent[1]["messages"][-1]["content"]


def test_gives_up():
    sent = []
    bad = json.dumps({**GOOD, "total": -5})
    with pytest.raises(ExtractionError) as info:
        extract_invoice(
            scripted([bad, bad, bad], sent), EMAIL, model="m", max_repairs=2
        )
    assert len(sent) == 3
    assert info.value.errors == ["- total: Input should be greater than or equal to 0"]
