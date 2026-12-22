"""P07 - Approval Gate, Budgets and an Audit Log  [Medium]  - SOLUTION

Original problem (not from LeetCode).

The model asks; your code decides. Wrap a tool executor so that sensitive
tools need a human's approval, every tool has an optional call budget, and
every decision is written to an audit log.

    gate = GuardedExecutor(execute, sensitive={"issue_refund"},
                           approve=ask_a_human, budgets={"issue_refund": 1})
    gate.call("issue_refund", {"order_id": "ORD-1", "amount": 20})

call(name, arguments) -> str     (the text the model gets back; never raises)
  1. Budget: if `name` has a budget and it has already been EXECUTED that
     many times, don't run it. Result:
         "error: budget exceeded for <name> (max <n> calls)"
     decision "over_budget".
  2. Sensitive tools: call approve(name, arguments).
       - True: execute, decision "approved".
       - False: don't execute. Result "denied: a human rejected this action",
         decision "denied".
       - approve raises: treat as a denial. Result
         "denied: approval failed", decision "denied".
  3. Other tools: execute, decision "auto".
  4. Executing: result = execute(name, arguments). If execute raises,
     result is "error: <ExceptionType>: <message>" (it still counts as
     executed).
  5. Append AuditEntry(name, arguments, decision, result) to self.audit for
     EVERY call, including denied and over-budget ones.

Denied and over-budget calls don't use up the budget. Store a copy of the
arguments in the audit entry, so later changes to the dict don't rewrite
history.

Concepts: wrappers, dictionaries as counters, audit trails.

Run the tests:
    uv run pytest day6_agents_and_mcp/solutions/p07_approval_gate.py
"""

from collections import Counter
from collections.abc import Callable
from dataclasses import dataclass


@dataclass
class AuditEntry:
    name: str
    arguments: dict
    decision: str  # "auto" | "approved" | "denied" | "over_budget"
    result: str


class GuardedExecutor:
    def __init__(
        self,
        execute: Callable[[str, dict], str],
        sensitive: set[str],
        approve: Callable[[str, dict], bool],
        budgets: dict[str, int] | None = None,
    ):
        self.execute = execute
        self.sensitive = set(sensitive)
        self.approve = approve
        self.budgets = dict(budgets or {})
        self.executed: Counter[str] = Counter()
        self.audit: list[AuditEntry] = []

    def _run(self, name: str, arguments: dict) -> str:
        self.executed[name] += 1
        try:
            return self.execute(name, arguments)
        except Exception as exc:
            return f"error: {type(exc).__name__}: {exc}"

    def call(self, name: str, arguments: dict) -> str:
        limit = self.budgets.get(name)
        if limit is not None and self.executed[name] >= limit:
            decision = "over_budget"
            result = f"error: budget exceeded for {name} (max {limit} calls)"
        elif name in self.sensitive:
            try:
                ok = self.approve(name, dict(arguments))
            except Exception:
                decision, result = "denied", "denied: approval failed"
            else:
                if ok:
                    decision, result = "approved", self._run(name, arguments)
                else:
                    decision, result = "denied", "denied: a human rejected this action"
        else:
            decision, result = "auto", self._run(name, arguments)
        self.audit.append(AuditEntry(name, dict(arguments), decision, result))
        return result


# --- Tests: don't edit below this line ---------------------------------------


def make(approve=lambda name, args: True, budgets=None):
    ran = []

    def execute(name, args):
        ran.append(name)
        if name == "broken":
            raise RuntimeError("database down")
        return f"{name} ok"

    gate = GuardedExecutor(execute, {"issue_refund", "broken"}, approve, budgets)
    return gate, ran


def test_auto_tools_run_without_approval():
    asked = []
    gate, ran = make(approve=lambda n, a: asked.append(n) or True)
    assert gate.call("get_order", {"id": 1}) == "get_order ok"
    assert ran == ["get_order"]
    assert asked == []
    assert gate.audit == [AuditEntry("get_order", {"id": 1}, "auto", "get_order ok")]


def test_sensitive_approved():
    asked = []

    def approve(name, args):
        asked.append((name, args))
        return True

    gate, ran = make(approve)
    assert gate.call("issue_refund", {"amount": 20}) == "issue_refund ok"
    assert asked == [("issue_refund", {"amount": 20})]
    assert gate.audit[-1].decision == "approved"


def test_sensitive_denied():
    gate, ran = make(approve=lambda n, a: False)
    assert (
        gate.call("issue_refund", {"amount": 999})
        == "denied: a human rejected this action"
    )
    assert ran == []
    assert gate.audit[-1] == AuditEntry(
        "issue_refund",
        {"amount": 999},
        "denied",
        "denied: a human rejected this action",
    )


def test_approver_failure_is_a_denial():
    def approve(name, args):
        raise TimeoutError("nobody answered")

    gate, ran = make(approve)
    assert gate.call("issue_refund", {}) == "denied: approval failed"
    assert ran == []


def test_budget():
    gate, ran = make(budgets={"issue_refund": 1, "search": 2})
    gate.call("issue_refund", {})
    assert gate.call("issue_refund", {}) == (
        "error: budget exceeded for issue_refund (max 1 calls)"
    )
    for _ in range(3):
        gate.call("search", {})
    assert ran == ["issue_refund", "search", "search"]
    assert [e.decision for e in gate.audit] == [
        "approved",
        "over_budget",
        "auto",
        "auto",
        "over_budget",
    ]


def test_denials_do_not_use_the_budget():
    answers = iter([False, True])
    gate, ran = make(approve=lambda n, a: next(answers), budgets={"issue_refund": 1})
    gate.call("issue_refund", {})
    assert gate.call("issue_refund", {}) == "issue_refund ok"


def test_execute_errors_become_results():
    gate, ran = make()
    assert gate.call("broken", {}) == "error: RuntimeError: database down"
    assert gate.audit[-1].decision == "approved"


def test_audit_keeps_a_copy():
    gate, _ = make()
    args = {"id": 1}
    gate.call("get_order", args)
    args["id"] = 2
    assert gate.audit[0].arguments == {"id": 1}
