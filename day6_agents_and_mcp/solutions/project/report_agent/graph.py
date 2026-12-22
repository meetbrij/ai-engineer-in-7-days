"""The LangGraph workflow:

START -> analyst -> writer -> reviewer --approved--------------> human
                      ^          |                                 |
                      |          +--issues, revisions < max--> writer
                      |          +--issues, no revisions left -> human
                      |                                            |
                      +------------- human: "revise" <-------------+
                                     human: "approve" -> publish -> END
                                     human: "reject"  -> END
"""

import operator
from typing import Annotated, TypedDict

from langgraph.graph import END, START, StateGraph
from langgraph.types import interrupt
from openai import AsyncOpenAI

from report_agent.agents import review_report, run_analyst, write_report
from report_agent.toolbox import McpToolbox


class ReportState(TypedDict, total=False):
    question: str
    findings: str
    analysis_complete: bool
    report: str
    approved: bool  # the reviewer's verdict on the current report
    issues: list[str]  # the reviewer's open issues
    revisions: int  # how many times the writer has revised
    human_feedback: str
    decision: str  # the human's last action
    status: str  # "published" | "rejected"
    log: Annotated[list[str], operator.add]


def parse_decision(value) -> tuple[str, str]:
    """Normalise what the human sent through Command(resume=...).

    A dict {"action": ..., "feedback": ...} or a plain string action.
    Returns (action, feedback). Actions: "approve", "revise", "reject";
    anything else counts as "reject". feedback defaults to "".
    """
    if isinstance(value, dict):
        action, feedback = value.get("action", ""), value.get("feedback", "")
    else:
        action, feedback = str(value), ""
    action = action.strip().lower()
    if action not in ("approve", "revise", "reject"):
        action = "reject"
    return action, str(feedback or "")


def build_graph(
    llm: AsyncOpenAI,
    toolbox: McpToolbox,
    *,
    model: str,
    max_steps: int = 8,
    max_revisions: int = 2,
    checkpointer=None,
):
    """Build and compile the graph (pass a checkpointer: the human step needs one).

    Nodes (all async except human and publish) and their updates:
      analyst:  run_analyst(...) -> findings, analysis_complete, revisions 0,
                log "analyst: <n> tool calls"
      writer:   feedback = the reviewer's issues, plus
                "Manager feedback: <text>" if human_feedback is set.
                report = await write_report(..., feedback). If there was any
                feedback, revisions + 1 and log "writer: revision <revisions>",
                else log "writer: draft". Clear human_feedback ("").
      reviewer: review_report(...) -> approved, issues ([] when approved),
                log "reviewer: approved" or "reviewer: <n> issues"
      human:    value = interrupt({"report": ..., "open_issues": issues,
                "analysis_complete": ...}); action, feedback =
                parse_decision(value). decision = action, log "human: <action>".
                revise: human_feedback = feedback, issues [].
                reject: status "rejected".
      publish:  status "published", log "publish"
    Edges: see the module docstring. After reviewer: approved -> human;
    issues and revisions < max_revisions -> writer; else -> human.
    After human: decision approve -> publish, revise -> writer, reject -> END.
    """

    async def analyst(state: ReportState) -> dict:
        findings = await run_analyst(llm, model, toolbox, state["question"], max_steps)
        return {
            "findings": findings.text,
            "analysis_complete": findings.complete,
            "revisions": 0,
            "log": [f"analyst: {findings.tool_calls} tool calls"],
        }

    async def writer(state: ReportState) -> dict:
        feedback = list(state.get("issues") or [])
        if state.get("human_feedback"):
            feedback.append(f"Manager feedback: {state['human_feedback']}")
        report = await write_report(
            llm, model, state["question"], state["findings"], feedback
        )
        revisions = state.get("revisions", 0) + (1 if feedback else 0)
        note = f"writer: revision {revisions}" if feedback else "writer: draft"
        return {
            "report": report,
            "revisions": revisions,
            "human_feedback": "",
            "log": [note],
        }

    async def reviewer(state: ReportState) -> dict:
        review = await review_report(
            llm, model, state["question"], state["findings"], state["report"]
        )
        issues = [] if review.approved else review.issues
        note = (
            "reviewer: approved"
            if review.approved
            else f"reviewer: {len(issues)} issues"
        )
        return {"approved": review.approved, "issues": issues, "log": [note]}

    def after_review(state: ReportState) -> str:
        if state["approved"] or state.get("revisions", 0) >= max_revisions:
            return "human"
        return "writer"

    def human(state: ReportState) -> dict:
        value = interrupt(
            {
                "report": state["report"],
                "open_issues": state.get("issues", []),
                "analysis_complete": state.get("analysis_complete", True),
            }
        )
        action, feedback = parse_decision(value)
        update: dict = {"decision": action, "log": [f"human: {action}"]}
        if action == "revise":
            update.update(human_feedback=feedback, issues=[])
        elif action == "reject":
            update["status"] = "rejected"
        return update

    def after_human(state: ReportState) -> str:
        if state["decision"] == "approve":
            return "publish"
        if state["decision"] == "revise":
            return "writer"
        return END

    def publish(state: ReportState) -> dict:
        return {"status": "published", "log": ["publish"]}

    graph = StateGraph(ReportState)
    graph.add_node("analyst", analyst)
    graph.add_node("writer", writer)
    graph.add_node("reviewer", reviewer)
    graph.add_node("human", human)
    graph.add_node("publish", publish)
    graph.add_edge(START, "analyst")
    graph.add_edge("analyst", "writer")
    graph.add_edge("writer", "reviewer")
    graph.add_conditional_edges("reviewer", after_review, ["writer", "human"])
    graph.add_conditional_edges("human", after_human, ["publish", "writer", END])
    graph.add_edge("publish", END)
    return graph.compile(checkpointer=checkpointer)
