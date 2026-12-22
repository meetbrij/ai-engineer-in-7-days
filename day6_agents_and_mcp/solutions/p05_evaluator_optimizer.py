"""P05 - Evaluator-Optimizer Loop  [Easy]  - SOLUTION

Original problem (not from LeetCode).

The evaluator-optimizer pattern: generate a draft, have a critic score it,
feed the critic's issues into the next draft, and stop when it's good
enough or after a fixed number of rounds. The generator and the evaluator
are plain callables here (in real code each one wraps an LLM call), so the
control flow is easy to test.

    result = refine(task, generate, evaluate, max_rounds=3, threshold=8)

  - generate(task, feedback) -> str, where feedback is the list of issues
    from the PREVIOUS critique ([] in round 1).
  - evaluate(task, draft) -> Critique(score: int 0..10, issues: list[str]).
  - Each round: generate a draft, evaluate it, record (draft, critique) in
    history. If critique.score >= threshold, stop: approved.
  - If no draft is approved after max_rounds, return the BEST draft (highest
    score; on a tie, the later one), with approved False.
  - RefineResult(output, approved, rounds, history). rounds is how many
    drafts were made.
  - Raise ValueError if max_rounds < 1.

Concepts: loops with early exit, callables as parameters, keeping the best.

Run the tests:
    uv run pytest day6_agents_and_mcp/solutions/p05_evaluator_optimizer.py
"""

from collections.abc import Callable
from dataclasses import dataclass, field

import pytest


@dataclass
class Critique:
    score: int
    issues: list[str] = field(default_factory=list)


@dataclass
class RefineResult:
    output: str
    approved: bool
    rounds: int
    history: list[tuple[str, Critique]]


def refine(
    task: str,
    generate: Callable[[str, list[str]], str],
    evaluate: Callable[[str, str], Critique],
    max_rounds: int = 3,
    threshold: int = 8,
) -> RefineResult:
    if max_rounds < 1:
        raise ValueError("max_rounds must be at least 1")
    history: list[tuple[str, Critique]] = []
    feedback: list[str] = []
    for round_no in range(1, max_rounds + 1):
        draft = generate(task, feedback)
        critique = evaluate(task, draft)
        history.append((draft, critique))
        if critique.score >= threshold:
            return RefineResult(draft, True, round_no, history)
        feedback = critique.issues
    best_draft, _ = max(
        enumerate(history), key=lambda item: (item[1][1].score, item[0])
    )[1]
    return RefineResult(best_draft, False, max_rounds, history)


# --- Tests: don't edit below this line ---------------------------------------


class Writer:
    def __init__(self):
        self.calls = []

    def __call__(self, task, feedback):
        self.calls.append(list(feedback))
        return f"draft {len(self.calls)}"


def scores(*values):
    it = iter(values)

    def evaluate(task, draft):
        score = next(it)
        return Critique(score, [] if score >= 8 else [f"fix {draft}"])

    return evaluate


def test_approved_first_round():
    writer = Writer()
    result = refine("t", writer, scores(9))
    assert (result.output, result.approved, result.rounds) == ("draft 1", True, 1)
    assert writer.calls == [[]]


def test_feedback_flows_into_next_round():
    writer = Writer()
    result = refine("t", writer, scores(4, 6, 8))
    assert (result.output, result.approved, result.rounds) == ("draft 3", True, 3)
    assert writer.calls == [[], ["fix draft 1"], ["fix draft 2"]]
    assert [c.score for _, c in result.history] == [4, 6, 8]


def test_best_draft_when_never_approved():
    result = refine("t", Writer(), scores(5, 7, 3), max_rounds=3)
    assert (result.output, result.approved, result.rounds) == ("draft 2", False, 3)


def test_tie_keeps_later_draft():
    result = refine("t", Writer(), scores(6, 6), max_rounds=2)
    assert result.output == "draft 2"


def test_threshold_and_task_passed():
    seen = []

    def evaluate(task, draft):
        seen.append((task, draft))
        return Critique(5)

    result = refine("write a summary", Writer(), evaluate, max_rounds=1, threshold=5)
    assert result.approved is True
    assert seen == [("write a summary", "draft 1")]


def test_invalid_rounds():
    with pytest.raises(ValueError):
        refine("t", Writer(), scores(), max_rounds=0)
