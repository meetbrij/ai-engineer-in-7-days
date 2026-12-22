"""The analyst agent, the writer and the reviewer, against a fake LLM and
the real MCP server (in-process)."""

import asyncio
import json
from pathlib import Path

from report_agent.agents import (
    ANALYST_PROMPT,
    INCOMPLETE,
    INVALID_REVIEW,
    REVIEWER_PROMPT,
    WRITER_PROMPT,
    Review,
    review_report,
    run_analyst,
    write_report,
    writer_messages,
)
from report_agent.analytics import load_sales
from report_agent.mcp_server import build_server
from report_agent.toolbox import McpToolbox

DATA = Path(__file__).resolve().parent.parent / "data" / "sales.csv"


def tool(name: str, **arguments) -> dict:
    return {"tool_calls": [(name, arguments)]}


def analyse(llm, question="Which region sells most?", max_steps=8):
    async def main():
        async with McpToolbox(build_server(load_sales(DATA))) as toolbox:
            findings = await run_analyst(llm, "m", toolbox, question, max_steps)
            return findings, toolbox

    return asyncio.run(main())


def test_analyst_uses_tools_then_answers(fake_llm):
    server, llm = fake_llm(
        [
            tool("revenue_by", dimension="region"),
            {
                "tool_calls": [
                    ("monthly_revenue", {"region": "West"}),
                    ("top_products", {"n": 1, "region": "West"}),
                ]
            },
            "  - West leads with 14082.0 (31.7%).  ",
        ]
    )
    findings, toolbox = analyse(llm)
    assert findings.text == "- West leads with 14082.0 (31.7%)."
    assert findings.tool_calls == 3
    assert findings.complete is True
    assert [c.name for c in toolbox.calls] == [
        "revenue_by",
        "monthly_revenue",
        "top_products",
    ]

    first = server.requests[0]
    assert first["messages"] == [
        {"role": "system", "content": ANALYST_PROMPT},
        {"role": "user", "content": "Which region sells most?"},
    ]
    assert first["temperature"] == 0
    assert {t["function"]["name"] for t in first["tools"]} == {
        "revenue_by",
        "monthly_revenue",
        "top_products",
    }
    second = server.requests[1]["messages"]
    assert second[2]["role"] == "assistant"
    assert second[2]["tool_calls"][0]["function"]["name"] == "revenue_by"
    assert second[3]["role"] == "tool"
    assert second[3]["tool_call_id"] == second[2]["tool_calls"][0]["id"]
    assert json.loads(second[3]["content"])["rows"][0]["region"] == "West"
    third = server.requests[2]["messages"]
    assert [m["role"] for m in third[4:]] == ["assistant", "tool", "tool"]


def test_analyst_sees_tool_errors(fake_llm):
    server, llm = fake_llm([tool("monthly_revenue", region="Mars"), "No such region."])
    findings, _ = analyse(llm)
    tool_message = server.requests[1]["messages"][-1]
    assert tool_message["content"].startswith("error: ")
    assert "unknown region 'Mars'" in tool_message["content"]
    assert findings.text == "No such region."


def test_analyst_step_limit(fake_llm):
    script = [tool("revenue_by", dimension="region") for _ in range(3)]
    server, llm = fake_llm(script)
    findings, _ = analyse(llm, max_steps=3)
    assert (findings.text, findings.tool_calls, findings.complete) == (
        INCOMPLETE,
        3,
        False,
    )
    assert len(server.requests) == 3


def test_writer_messages():
    assert writer_messages("Q?", "- a", []) == [
        {"role": "system", "content": WRITER_PROMPT},
        {"role": "user", "content": "Question: Q?\n\n<findings>\n- a\n</findings>"},
    ]
    with_feedback = writer_messages("Q?", "- a", ["Too long", "Missing title"])
    assert with_feedback[1]["content"] == (
        "Question: Q?\n\n<findings>\n- a\n</findings>\n\n"
        "Revise the report to fix these issues:\n- Too long\n- Missing title"
    )


def test_write_report(fake_llm):
    server, llm = fake_llm(["  # Report\nBody  "])
    report = asyncio.run(write_report(llm, "m", "Q?", "- a", ["Fix it"]))
    assert report == "# Report\nBody"
    body = server.requests[0]
    assert body["temperature"] == 0.3
    assert body["messages"] == writer_messages("Q?", "- a", ["Fix it"])


def test_review_report(fake_llm):
    server, llm = fake_llm(
        ['{"approved": false, "issues": ["Number 99 not in findings"]}']
    )
    review = asyncio.run(review_report(llm, "m", "Q?", "- a", "# R"))
    assert review == Review(approved=False, issues=["Number 99 not in findings"])
    body = server.requests[0]
    assert body["temperature"] == 0
    assert body["messages"] == [
        {"role": "system", "content": REVIEWER_PROMPT},
        {
            "role": "user",
            "content": "Question: Q?\n\n<findings>\n- a\n</findings>\n\n"
            "<report>\n# R\n</report>",
        },
    ]
    assert body["response_format"]["type"] == "json_schema"
    assert body["response_format"]["json_schema"]["name"] == "review"
    assert (
        body["response_format"]["json_schema"]["schema"] == Review.model_json_schema()
    )


def test_review_invalid_output(fake_llm):
    _, llm = fake_llm(["Looks great to me!"])
    review = asyncio.run(review_report(llm, "m", "Q?", "- a", "# R"))
    assert review == Review(approved=False, issues=[INVALID_REVIEW])
