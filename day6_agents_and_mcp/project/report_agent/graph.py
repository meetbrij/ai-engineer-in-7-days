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
    raise NotImplementedError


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

    raise NotImplementedError
