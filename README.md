# AI Engineer in 7 Days

My self-study sprint from Python fundamentals to a production-style AI
service: APIs, LLMs, agents, RAG, MCP, evaluation and cloud deployment.
The day-by-day plan is in [ROADMAP.md](ROADMAP.md).

No notebooks. Everything is plain `.py` files run with
[uv](https://docs.astral.sh/uv/).

## How each day works

Every day has the same three parts:

| Part | Where | What you do |
|------|-------|-------------|
| **Learn** | `dayN_*/README.md` | Read the theory. Copy the *Try it* snippets into `playground/scratch.py`, predict the output, run it, then open the *Output* fold to check. |
| **Practice** | `dayN_*/practice/` | Each file is one small problem: instructions, a function to fill in, and tests. Run its tests until they pass. |
| **Solutions** | `dayN_*/solutions/` | Worked answers with comments. Look after a real attempt. |
| **Project** (from Day 2) | `dayN_*/project/` | A bigger end-of-day program: stubs + an acceptance test suite. |

```bash
uv run playground/scratch.py                                  # run a snippet
uv run pytest day1_python_core/practice/p04_fizz_buzz.py      # test one problem
uv run pytest day1_python_core/practice                       # test the whole day
```

`playground/` is git-ignored, so it's yours to scribble in.

## Quick start

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh    # install uv (once)
uv sync                                            # create .venv with ruff + pytest
mkdir -p playground
```

Then open [day1_python_core/README.md](day1_python_core/README.md).

## Layout

```text
ai-engineer-in-7-days/
├── README.md
├── ROADMAP.md                 <- the 7-day plan
├── pyproject.toml             <- dependencies, ruff and pytest settings
├── vscode-settings/           <- copy into .vscode/ (see Day 1, section 1)
├── playground/                <- your scratch files (git-ignored)
├── day1_python_core/
│   ├── README.md              <- all of Day 1's theory
│   ├── practice/              <- p01_*.py ... p22_*.py
│   └── solutions/             <- same files, solved
├── day2_working_with_data/
│   ├── README.md
│   ├── data/                  <- sample CSVs
│   ├── practice/              <- p01_*.py ... p11_*.py
│   ├── project/               <- Order Analytics CLI skeleton + tests
│   └── solutions/             <- solved practice + solved project
├── day3_apis_and_services/
│   ├── README.md
│   ├── practice/              <- p01_*.py ... p10_*.py
│   ├── project/               <- Trip Planner API skeleton + tests
│   └── solutions/
├── day4_llms_and_prompting/
│   ├── README.md
│   ├── fake_llm.py            <- offline stand-in for a model (copy to playground/)
│   ├── practice/              <- p01_*.py ... p10_*.py
│   ├── project/               <- Support Ticket Copilot skeleton + tests
│   └── solutions/
├── day5_rag/
│   ├── README.md
│   ├── fake_llm.py            <- Day 4's fake plus embeddings (copy to playground/)
│   ├── data/help_center/      <- sample documents to index
│   ├── practice/              <- p01_*.py ... p09_*.py
│   └── solutions/
├── day6_agents_and_mcp/
│   ├── README.md
│   ├── fake_llm.py            <- Day 5's fake plus tool calls (copy to playground/)
│   ├── practice/              <- p01_*.py ... p10_*.py
│   ├── project/               <- Research & Report Agent skeleton + tests
│   └── solutions/
└── day7_production_and_cloud/
    ├── README.md
    ├── practice/              <- p01_*.py ... p11_*.py
    ├── service/               <- reference service: FastAPI, Docker, Compose, CI
    └── solutions/
```

## Progress

- [ ] **Day 1 — Python Core:** 22 LeetCode-style problems
- [ ] **Day 2 — Working with Data:** 11 practical tasks + Order Analytics CLI project
- [ ] **Day 3 — APIs & Services:** 10 practical tasks + Trip Planner API project
- [ ] **Day 4 — LLMs & Prompting:** 10 practical tasks + Support Ticket Copilot project
- [ ] **Day 5 — RAG:** 9 practical tasks (no project)
- [ ] **Day 6 — Agents & MCP:** 10 practical tasks + Research & Report Agent project
- [ ] **Day 7 — Production & Cloud:** 11 practical tasks + a reference service
