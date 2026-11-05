# AI Engineer in 7 Days

My self-study sprint from Python fundamentals to a production-style AI
service: APIs, LLMs, agents, RAG, MCP, evaluation and cloud deployment.
The day-by-day plan is in [ROADMAP.md](ROADMAP.md).

No notebooks. Everything is plain `.py` files run from the terminal or
VS Code, managed with [uv](https://docs.astral.sh/uv/).

## How every exercise file works

Each `exNN_*.py` file has two parts:

| Part | What it is | What you do |
|------|------------|-------------|
| **PART 1 — LEARN** | Working sample code with comments explaining each concept | Read it, run it, change values, break it on purpose |
| **PART 2 — PRACTICE** | Tasks marked `TODO` using the same concepts | Replace each `None` with your own code, re-run until every check says `PASS` |

Running a file prints the Part 1 demo output, then a scorecard for Part 2:

```text
[PASS] P1 - monthly_salary is an int
[TODO] P2 - not attempted yet
[FAIL] P3 - expected 'USD 1,250.50', got 'USD 1250.5'
```

Theory lives in each folder's `README.md`. Read it first, then open the
exercise files in order.

## Quick start

```bash
# 1. Install uv (once per machine) - details in day1_python_core/01_basics/README.md
curl -LsSf https://astral.sh/uv/install.sh | sh

# 2. From the repo root, create the virtual environment and install dev tools
uv sync

# 3. Run an exercise
uv run day1_python_core/01_basics/ex01_variables_and_data_types.py

# 4. Lint and format
uv run ruff check .
uv run ruff format .
```

> On a fresh clone, `ruff check .` reports ~14 issues in
> `day1_python_core/01_basics/ex03_input_fstrings_comments_pep8.py`. That's
> deliberate: practice task P9 is a messy block for you to clean up.

## Layout

```text
ai-engineer-in-7-days/
├── README.md
├── ROADMAP.md              <- the 7-day plan
├── pyproject.toml          <- dependencies + ruff settings
├── vscode-settings/        <- copy into .vscode/ (see Day 1 Topic 1)
├── day1_python_core/
│   ├── 01_basics/
│   ├── 02_control_flow/
│   ├── 03_data_structures/
│   ├── 04_functions/       <- next
│   └── 05_classes/
├── day2_working_with_data/
├── day3_apis_and_services/
├── day4_llms_and_prompting/
├── day5_agents/
├── day6_rag_and_mcp/
└── day7_production_and_cloud/
```

## Progress

- [ ] **Day 1 — Python Core:** basics ✅ · control flow ✅ · data structures ✅ · functions · classes
- [ ] **Day 2 — Working with Data** + Portfolio Analytics CLI
- [ ] **Day 3 — APIs & Services** + Market Snapshot API
- [ ] **Day 4 — LLMs & Prompting** + Advisor Copilot
- [ ] **Day 5 — Agents** + Research & Report Agent
- [ ] **Day 6 — RAG & MCP** + Knowledge Assistant
- [ ] **Day 7 — Production & Cloud** + Portfolio Insights Assistant capstone
