# Project: Research & Report Agent

A manager asks a business question in plain English ("Which region grew
fastest from October to December, and what drove it?"). The system answers
it with a short, checked report:

1. an **analyst** agent calls sales-analytics tools, served by your own
   **MCP server**, as many times as it needs, and writes down findings with
   exact figures;
2. a **writer** turns the findings into a short report;
3. a **reviewer** checks every number against the findings and the format,
   and sends the draft back with specific issues (up to a revision limit);
4. a **human** approves, asks for changes, or rejects. Nothing is published
   without that approval.

LangGraph holds it together, with a checkpointer so the run can pause at the
human step and resume.

```text
START -> analyst -> writer -> reviewer --approved-------------> human --approve--> publish -> END
                      ^          |--issues, revisions left--> writer      |--revise--> writer
                      |          '--issues, none left-------> human       '--reject--> END
```

It runs on **any OpenAI-compatible model** with tool calling: a local model
through Ollama (the default) or a cloud provider, by changing environment
variables only.

## What you start with

```text
project/
├── conftest.py                 <- makes `report_agent` importable in tests
├── data/sales.csv              <- 371 orders, July-December 2026
├── report_agent/
│   ├── config.py               <- done: Settings (REPORT_* env vars)
│   ├── analytics.py            <- done: revenue_by, monthly_revenue, top_products, dataset_summary
│   ├── cli.py                  <- done: runs the graph in the terminal and asks you to approve
│   ├── mcp_server.py           <- TODO: build_server (tools + a resource)
│   ├── toolbox.py              <- TODO: McpToolbox.__aenter__, call
│   ├── agents.py               <- TODO: run_analyst, writer_messages, write_report, review_report
│   └── graph.py                <- TODO: parse_decision, build_graph
└── tests/                      <- 33 tests; a fake OpenAI server, so no model needed
    ├── conftest.py
    ├── test_analytics.py       <- passes from the start: read it to learn the data
    ├── test_mcp_server.py
    ├── test_toolbox.py
    ├── test_agents.py
    └── test_graph.py
```

The prompts in `agents.py` are written for you. Read them: they're part of
the design (the analyst may only use tool numbers; the reviewer checks
numbers against the findings).

## Suggested order

| Step | What | Run |
|------|------|-----|
| 1 | `mcp_server.py`: `build_server` | `uv run pytest day6_agents_and_mcp/project/tests/test_mcp_server.py` |
| 2 | `toolbox.py`: `__aenter__`, `call` | `uv run pytest day6_agents_and_mcp/project/tests/test_toolbox.py` |
| 3 | `agents.py`: `run_analyst` | `uv run pytest day6_agents_and_mcp/project/tests/test_agents.py -k analyst` |
| 4 | `agents.py`: `writer_messages`, `write_report`, `review_report` | `uv run pytest day6_agents_and_mcp/project/tests/test_agents.py` |
| 5 | `graph.py`: `parse_decision`, `build_graph` | `uv run pytest day6_agents_and_mcp/project` |

Hints:

- **Server:** define the tools as nested functions inside `build_server`
  so they can use `df`. Wrap each analytics call so an `AnalyticsError`
  becomes a `ToolError` (practice p09). Return a **dict** from each tool, not
  a list: the SDK turns a list into one content block per item.
- **Toolbox:** `contextlib.AsyncExitStack` keeps the `Client` open between
  `__aenter__` and `__aexit__` (`await stack.enter_async_context(Client(...))`).
  `call` is practice p10 plus a call log.
- **Analyst:** it's practice p03's loop, async, with `toolbox.call` as the
  executor. Count tool calls, not LLM calls.
- **Graph:** the nodes are nested `async def` functions inside
  `build_graph`, so they can use `llm`, `toolbox` and `model`. The state's
  `log` uses the `operator.add` reducer, so each node returns a **list** with
  one new line. Put nothing after `interrupt(...)` that you don't want to
  re-run on resume.

## Run it for real

You need a model that's good at tool calling. Locally:

```bash
ollama pull qwen3:8b
cd day6_agents_and_mcp/project
uv run python -m report_agent.cli "Which region grew fastest from October to December?"
```

The CLI prints the draft and any open reviewer issues, then asks:

```text
approve / revise <what to change> / reject >
```

Approved reports are saved to `project/reports/`. The trace at the end lists
every node and every tool call with its arguments, so you can see how the
analyst worked.

A cloud model instead (any OpenAI-compatible endpoint):

```bash
export REPORT_BASE_URL="https://api.openai.com/v1"
export REPORT_API_KEY="sk-..."          # better: put these in a git-ignored .env
export REPORT_MODEL="<a tool-calling model from your provider>"
```

The MCP server also runs on its own, so you can explore the tools by hand
or plug them into Claude Desktop (see the Day 6 README, section 8):

```bash
npx @modelcontextprotocol/inspector uv run python -m report_agent.mcp_server
```

Questions to try:

- "Which region sells the most, and which products drive it?"
- "How did monthly revenue change in the South region?"
- "What were the top 3 products in November, and how does that compare with December?"
- "What was revenue in March 2026?" (not in the data: does the analyst say so?)

## Stretch goals

1. **Stdio transport.** In `cli.py`, connect to the server as a subprocess
   with `StdioServerParameters(command="uv", args=["run", "python", "-m",
   "report_agent.mcp_server"])` instead of the in-process object. Nothing
   else should change.
2. **Persistent runs.** Swap `InMemorySaver` for
   `langgraph-checkpoint-sqlite`'s saver, and let the CLI resume a paused run
   by `--thread` id in a new process.
3. **Approval for the analyst.** Add a tool that writes something (say,
   `create_promotion`) and require human approval before it runs (practice
   p07), using a second `interrupt`.
4. **Supervisor.** Replace the fixed edges with a supervisor node that uses
   structured output to choose the next worker (`analyst`, `writer`,
   `reviewer`, `FINISH`). Compare traces and cost with the fixed version.
5. **Number check in code.** Before the LLM reviewer, extract every number
   from the report with a regex and check it appears in the findings. Fail
   fast without an LLM call.
