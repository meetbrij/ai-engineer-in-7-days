r"""P01 - An LLM Judge with a Rubric  [Medium]  - SOLUTION

Original problem (not from LeetCode).

Build a reusable LLM-as-judge for ONE criterion, scored 1 to 5 against a
written rubric, with structured output and safe handling of bad replies.

    judge = Judge(client, model="judge", criterion="Faithfulness: ...",
                  rubric={1: "...", 2: "...", 3: "...", 4: "...", 5: "..."},
                  pass_score=4)
    result = judge.judge(question, answer, context=sources)

Judge(client, model, criterion, rubric, pass_score=4)
  - rubric must have exactly the keys 1, 2, 3, 4, 5, else ValueError.

build_messages(question, answer, context=None) -> list[dict]
  - system: "You are an evaluator.\nCriterion: <criterion>\nScores:\n"
    then one line per score "<n>: <description>" (1 to 5, in order), then
    "\nGive your reason first, then the score."
  - user: "<question>\n...\n</question>" style blocks, joined with "\n":
        <question>{question}</question>
        <context>{context}</context>       (only when context is not None)
        <answer>{answer}</answer>

judge(question, answer, context=None) -> JudgeResult
  - One call: model, temperature=0, messages=build_messages(...),
    response_format={"type": "json_schema",
                     "json_schema": {"name": "judgement", "schema": SCHEMA}}
    where SCHEMA (given) has "reason" (string) and "score" (integer 1-5).
  - Parse the JSON. If it isn't valid JSON, or "score" isn't an int from
    1 to 5 (bool doesn't count), return
        JudgeResult(score=None, passed=False, reason="invalid judge output", error=True)
  - Otherwise JudgeResult(score, passed=score >= pass_score, reason, False).

summarize(results) -> dict
  {"n": total, "errors": count, "pass_rate": passed / valid results,
   "mean_score": mean of valid scores}, both rounded to 3 decimals; 0.0 for
  both when there are no valid results.

Concepts: prompts as code, structured output, defensive parsing.

Run the tests:
    uv run pytest day7_production_and_cloud/solutions/p01_llm_judge.py
"""

import json
from dataclasses import dataclass

import httpx
import pytest
from openai import OpenAI

SCHEMA = {
    "type": "object",
    "properties": {
        "reason": {"type": "string"},
        "score": {"type": "integer", "minimum": 1, "maximum": 5},
    },
    "required": ["reason", "score"],
    "additionalProperties": False,
}


@dataclass
class JudgeResult:
    score: int | None
    passed: bool
    reason: str
    error: bool = False


class Judge:
    def __init__(
        self,
        client: OpenAI,
        model: str,
        criterion: str,
        rubric: dict[int, str],
        pass_score: int = 4,
    ):
        if set(rubric) != {1, 2, 3, 4, 5}:
            raise ValueError(
                "the rubric needs a description for each score from 1 to 5"
            )
        self.client = client
        self.model = model
        self.criterion = criterion
        self.rubric = rubric
        self.pass_score = pass_score

    def build_messages(
        self, question: str, answer: str, context: str | None = None
    ) -> list[dict]:
        scores = "\n".join(f"{n}: {self.rubric[n]}" for n in range(1, 6))
        system = (
            f"You are an evaluator.\nCriterion: {self.criterion}\nScores:\n{scores}"
            "\nGive your reason first, then the score."
        )
        blocks = [f"<question>{question}</question>"]
        if context is not None:
            blocks.append(f"<context>{context}</context>")
        blocks.append(f"<answer>{answer}</answer>")
        return [
            {"role": "system", "content": system},
            {"role": "user", "content": "\n".join(blocks)},
        ]

    def judge(
        self, question: str, answer: str, context: str | None = None
    ) -> JudgeResult:
        response = self.client.chat.completions.create(
            model=self.model,
            temperature=0,
            messages=self.build_messages(question, answer, context),
            response_format={
                "type": "json_schema",
                "json_schema": {"name": "judgement", "schema": SCHEMA},
            },
        )
        invalid = JudgeResult(None, False, "invalid judge output", error=True)
        try:
            data = json.loads(response.choices[0].message.content or "")
        except json.JSONDecodeError:
            return invalid
        score = data.get("score") if isinstance(data, dict) else None
        if type(score) is not int or not 1 <= score <= 5:  # bool is an int subclass
            return invalid
        return JudgeResult(score, score >= self.pass_score, str(data.get("reason", "")))


def summarize(results: list[JudgeResult]) -> dict:
    valid = [r for r in results if not r.error]
    if not valid:
        return {
            "n": len(results),
            "errors": len(results),
            "pass_rate": 0.0,
            "mean_score": 0.0,
        }
    return {
        "n": len(results),
        "errors": len(results) - len(valid),
        "pass_rate": round(sum(r.passed for r in valid) / len(valid), 3),
        "mean_score": round(sum(r.score for r in valid) / len(valid), 3),
    }


# --- Tests: don't edit below this line ---------------------------------------


def fake_client(handler) -> OpenAI:
    """An OpenAI client whose chat requests go to handler(body) -> httpx.Response."""

    def transport(request: httpx.Request) -> httpx.Response:
        return handler(json.loads(request.content))

    return OpenAI(
        base_url="https://fake.local/v1",
        api_key="test",
        max_retries=0,
        http_client=httpx.Client(transport=httpx.MockTransport(transport)),
    )


def completion(content=None, tool_calls=None):
    """A chat completion: text, or tool calls given as [(id, name, args), ...]."""
    message = {"role": "assistant", "content": content}
    if tool_calls:
        message["tool_calls"] = [
            {
                "id": call_id,
                "type": "function",
                "function": {
                    "name": name,
                    "arguments": args if isinstance(args, str) else json.dumps(args),
                },
            }
            for call_id, name, args in tool_calls
        ]
    return httpx.Response(
        200,
        json={
            "id": "c1",
            "object": "chat.completion",
            "created": 0,
            "model": "m",
            "choices": [
                {
                    "index": 0,
                    "message": message,
                    "finish_reason": "tool_calls" if tool_calls else "stop",
                }
            ],
            "usage": {"prompt_tokens": 10, "completion_tokens": 5, "total_tokens": 15},
        },
    )


class Script:
    """Answers requests with the given responses in order and records bodies."""

    def __init__(self, *responses):
        self.responses = list(responses)
        self.bodies: list[dict] = []

    def __call__(self, body: dict) -> httpx.Response:
        self.bodies.append(body)
        return self.responses.pop(0)


RUBRIC = {
    1: "contradicts the sources",
    2: "mostly unsupported",
    3: "partly supported",
    4: "supported, minor gaps",
    5: "fully supported",
}


def make(*replies, pass_score=4):
    script = Script(*[completion(r) for r in replies])
    judge = Judge(fake_client(script), "judge", "Faithfulness", RUBRIC, pass_score)
    return judge, script


def test_rubric_must_cover_1_to_5():
    with pytest.raises(ValueError):
        Judge(fake_client(Script()), "j", "c", {1: "a", 2: "b", 3: "c", 4: "d"})


def test_build_messages():
    judge, _ = make()
    system, user = judge.build_messages("Q?", "A.", context="S.")
    assert system == {
        "role": "system",
        "content": "You are an evaluator.\nCriterion: Faithfulness\nScores:\n"
        "1: contradicts the sources\n2: mostly unsupported\n3: partly supported\n"
        "4: supported, minor gaps\n5: fully supported\n"
        "Give your reason first, then the score.",
    }
    assert user == {
        "role": "user",
        "content": "<question>Q?</question>\n<context>S.</context>\n"
        "<answer>A.</answer>",
    }
    no_context = judge.build_messages("Q?", "A.")[1]["content"]
    assert no_context == "<question>Q?</question>\n<answer>A.</answer>"


def test_judge_call():
    judge, script = make('{"reason": "All supported.", "score": 5}')
    result = judge.judge("Q?", "A.", "S.")
    assert result == JudgeResult(5, True, "All supported.", False)
    body = script.bodies[0]
    assert body["model"] == "judge"
    assert body["temperature"] == 0
    assert body["messages"] == judge.build_messages("Q?", "A.", "S.")
    assert body["response_format"] == {
        "type": "json_schema",
        "json_schema": {"name": "judgement", "schema": SCHEMA},
    }


def test_pass_threshold():
    judge, _ = make(
        '{"reason": "r", "score": 3}', '{"reason": "r", "score": 3}', pass_score=3
    )
    assert judge.judge("q", "a").passed is True
    strict, _ = make('{"reason": "r", "score": 3}')
    assert strict.judge("q", "a").passed is False


@pytest.mark.parametrize(
    "reply",
    [
        "Score: 5",
        "[5]",
        '{"reason": "r"}',
        '{"reason": "r", "score": 6}',
        '{"reason": "r", "score": "5"}',
        '{"reason": "r", "score": true}',
    ],
)
def test_invalid_output(reply):
    judge, _ = make(reply)
    assert judge.judge("q", "a") == JudgeResult(
        None, False, "invalid judge output", True
    )


def test_summarize():
    results = [
        JudgeResult(5, True, ""),
        JudgeResult(2, False, ""),
        JudgeResult(4, True, ""),
        JudgeResult(None, False, "invalid judge output", True),
    ]
    assert summarize(results) == {
        "n": 4,
        "errors": 1,
        "pass_rate": 0.667,
        "mean_score": 3.667,
    }
    assert summarize([]) == {"n": 0, "errors": 0, "pass_rate": 0.0, "mean_score": 0.0}
