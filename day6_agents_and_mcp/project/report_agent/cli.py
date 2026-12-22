"""Run the Research & Report Agent from the terminal (given).

cd day6_agents_and_mcp/project
uv run python -m report_agent.cli "Which region grew fastest from October to December?"
"""

import argparse
import asyncio
from datetime import datetime

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command
from openai import AsyncOpenAI

from report_agent.analytics import load_sales
from report_agent.config import get_settings
from report_agent.graph import build_graph
from report_agent.mcp_server import build_server
from report_agent.toolbox import McpToolbox


def ask_human(payload: dict) -> dict:
    print("\n" + "=" * 70 + "\n" + payload["report"] + "\n" + "=" * 70)
    if not payload["analysis_complete"]:
        print(
            "WARNING: the analyst hit its step limit; the findings may be incomplete."
        )
    for issue in payload["open_issues"]:
        print(f"Reviewer issue still open: {issue}")
    answer = input("approve / revise <what to change> / reject > ").strip()
    action, _, feedback = answer.partition(" ")
    return {"action": action, "feedback": feedback}


async def main(question: str) -> None:
    settings = get_settings()
    llm = AsyncOpenAI(
        base_url=settings.base_url,
        api_key=settings.api_key.get_secret_value(),
        timeout=settings.timeout_s,
        max_retries=settings.max_retries,
    )
    server = build_server(load_sales(settings.data_path))
    async with McpToolbox(server) as toolbox:
        app = build_graph(
            llm,
            toolbox,
            model=settings.model,
            max_steps=settings.max_steps,
            max_revisions=settings.max_revisions,
            checkpointer=InMemorySaver(),
        )
        config = {"configurable": {"thread_id": datetime.now().isoformat()}}
        print(f"Working on: {question} (model {settings.model})")
        result = await app.ainvoke({"question": question, "log": []}, config)
        while "__interrupt__" in result:
            decision = ask_human(result["__interrupt__"][0].value)
            result = await app.ainvoke(Command(resume=decision), config)

        print("\nTrace:", " -> ".join(result["log"]))
        for call in toolbox.calls:
            print(f"  tool {call.name}({call.arguments}) ok={call.ok}")
        if result.get("status") == "published":
            settings.output_dir.mkdir(parents=True, exist_ok=True)
            path = settings.output_dir / f"report-{datetime.now():%Y%m%d-%H%M%S}.md"
            path.write_text(result["report"] + "\n", encoding="utf-8")
            print(f"Published: {path}")
        else:
            print("Not published.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("question")
    asyncio.run(main(parser.parse_args().question))
