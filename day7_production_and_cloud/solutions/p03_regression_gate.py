"""P03 - A Regression Gate for Evals  [Medium]  - SOLUTION

Original problem (not from LeetCode).

Run the eval suite on the current version (baseline) and on a change
(candidate), then decide whether the change may ship.

CaseResult(score: float 0..1, passed: bool)

mean_of_runs(runs) -> dict[str, CaseResult]
  - runs: a list of {case_id: CaseResult} from repeated runs of the same
    suite (LLM outputs vary, so teams run flaky suites several times).
  - Per case: score = the mean score, rounded to 4 decimals; passed = True if
    the case passed in MORE than half of the runs.
  - Every run must have the same case ids, else ValueError. No runs:
    ValueError.

compare(baseline, candidate, *, max_drop=0.02, critical=frozenset()) -> GateReport
  - Both dicts must have the same case ids, else ValueError naming the
    missing ones.
  - baseline_mean, candidate_mean: mean score over all cases, rounded to 4;
    delta = candidate_mean - baseline_mean, rounded to 4.
  - newly_failing: ids that passed in the baseline and fail in the
    candidate; newly_passing: the reverse. Both sorted.
  - reasons to block, in this order:
      "mean score dropped by <x> (allowed <max_drop>)" when delta < -max_drop,
          with x = abs(delta) formatted with 4 decimals;
      "critical case failed: <id>" for each critical case that fails in the
          candidate (sorted), whether or not it failed before.
  - passed is True when there are no reasons.

Concepts: aggregation, set operations, explicit release criteria.

Run the tests:
    uv run pytest day7_production_and_cloud/solutions/p03_regression_gate.py
"""

from dataclasses import dataclass, field

import pytest


@dataclass(frozen=True)
class CaseResult:
    score: float
    passed: bool


@dataclass
class GateReport:
    passed: bool
    baseline_mean: float
    candidate_mean: float
    delta: float
    newly_failing: list[str] = field(default_factory=list)
    newly_passing: list[str] = field(default_factory=list)
    reasons: list[str] = field(default_factory=list)


def mean_of_runs(runs: list[dict[str, CaseResult]]) -> dict[str, CaseResult]:
    if not runs:
        raise ValueError("need at least one run")
    ids = set(runs[0])
    if any(set(run) != ids for run in runs):
        raise ValueError("every run must contain the same cases")
    combined = {}
    for case_id in runs[0]:
        results = [run[case_id] for run in runs]
        score = round(sum(r.score for r in results) / len(results), 4)
        passed = sum(r.passed for r in results) > len(results) / 2
        combined[case_id] = CaseResult(score, passed)
    return combined


def _mean(results: dict[str, CaseResult]) -> float:
    return round(sum(r.score for r in results.values()) / len(results), 4)


def compare(
    baseline: dict[str, CaseResult],
    candidate: dict[str, CaseResult],
    *,
    max_drop: float = 0.02,
    critical: frozenset[str] | set[str] = frozenset(),
) -> GateReport:
    missing = set(baseline) ^ set(candidate)
    if missing:
        raise ValueError(f"case ids differ: {sorted(missing)}")
    base_mean, cand_mean = _mean(baseline), _mean(candidate)
    delta = round(cand_mean - base_mean, 4)
    newly_failing = sorted(
        c for c in baseline if baseline[c].passed and not candidate[c].passed
    )
    newly_passing = sorted(
        c for c in baseline if not baseline[c].passed and candidate[c].passed
    )
    reasons = []
    if delta < -max_drop:
        reasons.append(f"mean score dropped by {abs(delta):.4f} (allowed {max_drop})")
    for case_id in sorted(critical):
        if case_id in candidate and not candidate[case_id].passed:
            reasons.append(f"critical case failed: {case_id}")
    return GateReport(
        not reasons, base_mean, cand_mean, delta, newly_failing, newly_passing, reasons
    )


# --- Tests: don't edit below this line ---------------------------------------


def results(**cases):
    return {k: CaseResult(v, v >= 0.5) for k, v in cases.items()}


BASE = results(a=0.9, b=0.8, c=0.4, d=1.0)


def test_better_candidate_passes():
    report = compare(BASE, results(a=0.9, b=0.9, c=0.7, d=1.0))
    assert report.passed is True
    assert (report.baseline_mean, report.candidate_mean, report.delta) == (
        0.775,
        0.875,
        0.1,
    )
    assert report.newly_passing == ["c"]
    assert report.newly_failing == []
    assert report.reasons == []


def test_small_drop_within_tolerance():
    report = compare(BASE, results(a=0.88, b=0.8, c=0.4, d=0.98))
    assert report.delta == -0.01
    assert report.passed is True


def test_drop_blocks():
    report = compare(BASE, results(a=0.6, b=0.8, c=0.4, d=0.9))
    assert report.delta == -0.1
    assert report.passed is False
    assert report.reasons == ["mean score dropped by 0.1000 (allowed 0.02)"]


def test_critical_case_blocks_even_if_mean_improves():
    candidate = results(a=1.0, b=1.0, c=1.0, d=0.3)
    report = compare(BASE, candidate, critical={"d", "a"})
    assert report.delta > 0
    assert report.passed is False
    assert report.reasons == ["critical case failed: d"]
    assert report.newly_failing == ["d"]


def test_critical_failing_in_both_still_blocks():
    report = compare(BASE, BASE, critical={"c"})
    assert report.reasons == ["critical case failed: c"]


def test_case_ids_must_match():
    with pytest.raises(ValueError, match="e"):
        compare(BASE, {**BASE, "e": CaseResult(1.0, True)})


def test_mean_of_runs():
    runs = [
        {"a": CaseResult(1.0, True), "b": CaseResult(0.0, False)},
        {"a": CaseResult(0.5, True), "b": CaseResult(1.0, True)},
        {"a": CaseResult(0.0, False), "b": CaseResult(0.0, False)},
    ]
    combined = mean_of_runs(runs)
    assert combined == {"a": CaseResult(0.5, True), "b": CaseResult(0.3333, False)}


def test_mean_of_runs_tie_is_not_a_pass():
    runs = [{"a": CaseResult(1.0, True)}, {"a": CaseResult(0.0, False)}]
    assert mean_of_runs(runs)["a"].passed is False


def test_mean_of_runs_errors():
    with pytest.raises(ValueError):
        mean_of_runs([])
    with pytest.raises(ValueError):
        mean_of_runs([{"a": CaseResult(1, True)}, {"b": CaseResult(1, True)}])
