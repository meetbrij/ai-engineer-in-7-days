"""The whole workflow: analyst -> writer -> reviewer (-> writer ...) -> human."""

import asyncio
from pathlib import Path

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command

from report_agent.analytics import load_sales
from report_agent.graph import build_graph, parse_decision
from report_agent.mcp_server import build_server
from report_agent.toolbox import McpToolbox

DATA = Path(__file__).resolve().parent.parent / "data" / "sales.csv"
APPROVED = '{"approved": true, "issues": []}'
QUESTION = {"question": "Which region sells most?", "log": []}


def tool(name: str, **arguments) -> dict:
    return {"tool_calls": [(name, arguments)]}


def issues(*texts) -> str:
    quoted = ", ".join(f'"{t}"' for t in texts)
    return f'{{"approved": false, "issues": [{quoted}]}}'


def run(llm, *resumes, max_revisions=2):
    """Start a run, then resume it once per value in `resumes`.
    Returns every result (the first one plus one per resume)."""

    async def main():
        async with McpToolbox(build_server(load_sales(DATA))) as toolbox:
            app = build_graph(
                llm,
                toolbox,
                model="m",
                max_revisions=max_revisions,
                checkpointer=InMemorySaver(),
            )
            config = {"configurable": {"thread_id": "test"}}
            results = [await app.ainvoke(dict(QUESTION), config)]
            for value in resumes:
                results.append(await app.ainvoke(Command(resume=value), config))
            return results

    return asyncio.run(main())


def test_parse_decision():
    assert parse_decision({"action": "Revise", "feedback": "shorter"}) == (
        "revise",
        "shorter",
    )
    assert parse_decision("approve") == ("approve", "")
    assert parse_decision({"action": "maybe"}) == ("reject", "")
    assert parse_decision(None) == ("reject", "")


def test_happy_path(fake_llm):
    server, llm = fake_llm(
        [
            tool("revenue_by", dimension="region"),
            "- West: 14082.0",
            "# Report v1",
            APPROVED,
        ]
    )
    paused, done = run(llm, "approve")
    payload = paused["__interrupt__"][0].value
    assert payload == {
        "report": "# Report v1",
        "open_issues": [],
        "analysis_complete": True,
    }
    assert done["status"] == "published"
    assert done["log"] == [
        "analyst: 1 tool calls",
        "writer: draft",
        "reviewer: approved",
        "human: approve",
        "publish",
    ]
    assert done["findings"] == "- West: 14082.0"
    assert len(server.requests) == 4


def test_reviewer_sends_it_back(fake_llm):
    server, llm = fake_llm(
        ["- West: 14082.0", "# v1", issues("No next steps"), "# v2", APPROVED]
    )
    paused, done = run(llm, "approve")
    assert paused["report"] == "# v2"
    assert done["log"] == [
        "analyst: 0 tool calls",
        "writer: draft",
        "reviewer: 1 issues",
        "writer: revision 1",
        "reviewer: approved",
        "human: approve",
        "publish",
    ]
    rewrite = server.requests[3]["messages"][1]["content"]
    assert rewrite.endswith("Revise the report to fix these issues:\n- No next steps")


def test_revision_limit_hands_open_issues_to_human(fake_llm):
    script = ["- findings", "# v1", issues("A"), "# v2", issues("B", "C")]
    _, llm = fake_llm(script)
    paused, done = run(llm, "reject", max_revisions=1)
    assert paused["__interrupt__"][0].value == {
        "report": "# v2",
        "open_issues": ["B", "C"],
        "analysis_complete": True,
    }
    assert done["status"] == "rejected"
    assert done["log"][-3:] == [
        "writer: revision 1",
        "reviewer: 2 issues",
        "human: reject",
    ]


def test_human_asks_for_changes(fake_llm):
    server, llm = fake_llm(["- findings", "# v1", APPROVED, "# v2", APPROVED])
    first, second, done = run(
        llm, {"action": "revise", "feedback": "Add a chart idea"}, "approve"
    )
    assert first["report"] == "# v1"
    assert second["report"] == "# v2"
    assert done["status"] == "published"
    assert done["log"][3:] == [
        "human: revise",
        "writer: revision 1",
        "reviewer: approved",
        "human: approve",
        "publish",
    ]
    rewrite = server.requests[3]["messages"][1]["content"]
    assert rewrite.endswith("- Manager feedback: Add a chart idea")
    assert done["human_feedback"] == ""


def test_incomplete_analysis_is_flagged(fake_llm):
    script = [tool("revenue_by", dimension="region")] * 2 + ["# v1", APPROVED]
    _, llm = fake_llm(script)

    async def main():
        async with McpToolbox(build_server(load_sales(DATA))) as toolbox:
            app = build_graph(
                llm, toolbox, model="m", max_steps=2, checkpointer=InMemorySaver()
            )
            config = {"configurable": {"thread_id": "t"}}
            return await app.ainvoke(dict(QUESTION), config)

    paused = asyncio.run(main())
    assert paused["__interrupt__"][0].value["analysis_complete"] is False
    assert paused["log"][0] == "analyst: 2 tool calls"
