"""P02 - Validate a Judge Against Humans  [Easy]  - SOLUTION

Original problem (not from LeetCode).

Before you trust an LLM judge, compare its verdicts with human labels on the
same cases. Raw accuracy can mislead: if 90% of answers pass, a judge that
always says "pass" is 90% accurate and useless. Cohen's kappa corrects for
agreement expected by chance.

agreement(human, judge) -> Agreement
  - human and judge are lists of bools (True = pass), same length, at least
    one item; else ValueError.
  - confusion, with the HUMAN label as the truth and "pass" as positive:
        tp: both pass      fn: human pass, judge fail
        fp: human fail, judge pass      tn: both fail
  - accuracy = (tp + tn) / n
  - kappa = (po - pe) / (1 - pe), where po = accuracy and
        pe = P(human pass) * P(judge pass) + P(human fail) * P(judge fail)
    If pe == 1 (both always give the same single label), kappa is 1.0 when
    po == 1, else 0.0.
  - accuracy and kappa rounded to 3 decimals.
  - disagreements: the indexes where they differ, in order.

trust_judge(result, min_kappa=0.6, min_n=30) -> bool
  True only with at least min_n cases AND kappa >= min_kappa.

(Rule of thumb: kappa above 0.6 is "substantial" agreement, above 0.8
"almost perfect".)

Concepts: confusion matrices, chance-corrected agreement.

Run the tests:
    uv run pytest day7_production_and_cloud/solutions/p02_judge_agreement.py
"""

from dataclasses import dataclass, field

import pytest


@dataclass
class Agreement:
    n: int
    accuracy: float
    kappa: float
    confusion: dict[str, int]
    disagreements: list[int] = field(default_factory=list)


def agreement(human: list[bool], judge: list[bool]) -> Agreement:
    if not human or len(human) != len(judge):
        raise ValueError("need two non-empty label lists of the same length")
    n = len(human)
    pairs = list(zip(human, judge, strict=True))
    confusion = {
        "tp": sum(h and j for h, j in pairs),
        "fn": sum(h and not j for h, j in pairs),
        "fp": sum(not h and j for h, j in pairs),
        "tn": sum(not h and not j for h, j in pairs),
    }
    po = (confusion["tp"] + confusion["tn"]) / n
    human_pass = sum(human) / n
    judge_pass = sum(judge) / n
    pe = human_pass * judge_pass + (1 - human_pass) * (1 - judge_pass)
    if pe == 1:
        kappa = 1.0 if po == 1 else 0.0
    else:
        kappa = (po - pe) / (1 - pe)
    disagreements = [i for i, (h, j) in enumerate(pairs) if h != j]
    return Agreement(n, round(po, 3), round(kappa, 3), confusion, disagreements)


def trust_judge(result: Agreement, min_kappa: float = 0.6, min_n: int = 30) -> bool:
    return result.n >= min_n and result.kappa >= min_kappa


# --- Tests: don't edit below this line ---------------------------------------

T, F = True, False


def test_basic():
    human = [T, T, T, F, F, T, F, T]
    judge = [T, T, F, F, T, T, F, T]
    result = agreement(human, judge)
    assert result.n == 8
    assert result.confusion == {"tp": 4, "fn": 1, "fp": 1, "tn": 2}
    assert result.accuracy == 0.75
    # po = 0.75; pe = 5/8 * 5/8 + 3/8 * 3/8 = 0.53125
    assert result.kappa == round((0.75 - 0.53125) / (1 - 0.53125), 3)
    assert result.disagreements == [2, 4]


def test_always_pass_judge_has_zero_kappa():
    human = [T] * 9 + [F]
    result = agreement(human, [T] * 10)
    assert result.accuracy == 0.9
    assert result.kappa == 0.0


def test_perfect_and_opposite():
    labels = [T, F, T, F]
    assert agreement(labels, labels).kappa == 1.0
    assert agreement(labels, [not x for x in labels]).kappa == -1.0


def test_single_label_everywhere():
    assert agreement([T, T], [T, T]).kappa == 1.0


def test_errors():
    with pytest.raises(ValueError):
        agreement([], [])
    with pytest.raises(ValueError):
        agreement([T], [T, F])


def test_trust_judge():
    good = Agreement(40, 0.9, 0.75, {})
    assert trust_judge(good) is True
    assert trust_judge(Agreement(20, 0.9, 0.75, {})) is False
    assert trust_judge(Agreement(40, 0.9, 0.55, {})) is False
    assert trust_judge(good, min_kappa=0.8) is False
