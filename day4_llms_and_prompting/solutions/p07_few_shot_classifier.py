"""P07 - Few-Shot Classifier  [Medium]  - SOLUTION

Original problem (not from LeetCode).

Classify customer messages into one of LABELS with a few-shot prompt, and
parse the model's reply robustly.

build_messages(text, examples)
    [system SYSTEM_PROMPT]
    then for each (example_text, label): user "<message>{example_text}</message>",
                                         assistant label
    then user "<message>{text}</message>"

parse_label(reply) -> one of LABELS. Models don't always obey "label only":
    - lower-case it and find the words in it (re.findall(r"[a-z]+", ...))
    - map SYNONYMS to labels (e.g. "payment" -> "billing")
    - if exactly ONE distinct label is mentioned, return it
    - otherwise (none, or several different ones) return "other"
    e.g. "Billing."        -> "billing"
         "Label: account"  -> "account"
         "It's a crash"    -> "bug"      (synonym)
         "bug or billing?" -> "other"    (ambiguous)

classify(client, text, *, model, examples=EXAMPLES) -> label
    call the model with build_messages(...), temperature=0, max_tokens=10,
    and return parse_label(content)

Concepts: few-shot prompting, delimiters, defensive output parsing,
regex, sets.

Run the tests:
    uv run pytest day4_llms_and_prompting/solutions/p07_few_shot_classifier.py
"""

import json
import re

import httpx
import pytest
from openai import OpenAI

LABELS = ("bug", "billing", "account", "other")
SYNONYMS = {
    "crash": "bug",
    "error": "bug",
    "payment": "billing",
    "refund": "billing",
    "invoice": "billing",
    "login": "account",
    "password": "account",
}
SYSTEM_PROMPT = (
    "Label the customer message in <message> tags with exactly one word: "
    "bug, billing, account or other. Reply with the label only."
)
EXAMPLES = [
    ("The app crashes when I open settings", "bug"),
    ("Why was I charged twice?", "billing"),
    ("How do I change my email address?", "account"),
]


def build_messages(text: str, examples: list[tuple[str, str]]) -> list[dict]:
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    for example_text, label in examples:
        messages.append(
            {"role": "user", "content": f"<message>{example_text}</message>"}
        )
        messages.append({"role": "assistant", "content": label})
    messages.append({"role": "user", "content": f"<message>{text}</message>"})
    return messages


def parse_label(reply: str) -> str:
    words = re.findall(r"[a-z]+", reply.lower())
    found = {SYNONYMS.get(word, word) for word in words} & set(LABELS)
    return found.pop() if len(found) == 1 else "other"


def classify(
    client: OpenAI, text: str, *, model: str, examples: list[tuple[str, str]] = EXAMPLES
) -> str:
    response = client.chat.completions.create(
        model=model,
        messages=build_messages(text, examples),
        temperature=0,
        max_tokens=10,
    )
    return parse_label(response.choices[0].message.content or "")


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


def test_build_messages():
    msgs = build_messages("Card declined", [("App froze", "bug")])
    assert msgs == [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": "<message>App froze</message>"},
        {"role": "assistant", "content": "bug"},
        {"role": "user", "content": "<message>Card declined</message>"},
    ]


@pytest.mark.parametrize(
    ("reply", "label"),
    [
        ("billing", "billing"),
        ("Billing.", "billing"),
        ("  ACCOUNT\n", "account"),
        ("Label: account", "account"),
        ("It's a crash", "bug"),
        ("This is about a refund", "billing"),
        ("bug or billing?", "other"),
        ("I don't know", "other"),
        ("", "other"),
        ("other", "other"),
        ("billing billing", "billing"),
    ],
)
def test_parse_label(reply, label):
    assert parse_label(reply) == label


def test_classify_sends_few_shot_prompt():
    sent = []

    def handler(body):
        sent.append(body)
        return completion("Account.")

    label = classify(fake_client(handler), "Can't log in", model="tiny")
    assert label == "account"
    body = sent[0]
    assert (body["temperature"], body["max_tokens"], body["model"]) == (0, 10, "tiny")
    assert len(body["messages"]) == 1 + 2 * len(EXAMPLES) + 1
    assert body["messages"][-1]["content"] == "<message>Can't log in</message>"
