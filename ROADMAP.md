# 7-Day Roadmap

An intensive, breadth-first plan to go from Python to shipping a
production-style AI service in one week. Each day ends with a small build
that uses everything from that day. Expect full days. Seven days gets you
working fluency across the stack; depth comes from building more.

**Principles**

- Scripts only, run with `uv run`. No notebooks.
- Learn by doing: every topic has a teach-then-practice exercise file.
- Each day's build reuses earlier code, so the week adds up to one system.
- Tooling (uv, ruff, pytest, `.env`) is picked up as we go, not taught as
  separate topics.
- Examples use wealth-management and trading data throughout.

---

## Day 1 — Python Core

| # | Topic | Key ideas |
|---|-------|-----------|
| 1 | Basics | uv setup, types, casting, operators, input, f-strings, PEP 8 with ruff |
| 2 | Control flow | `if` / `match`, loops, `enumerate` / `zip`, break / continue, loop-else, classic patterns |
| 3 | Data structures | strings, list, tuple, set, dict, comprehensions, `sorted(key=)`, nested JSON-like data |
| 4 | Functions | parameters, `*args` / `**kwargs`, scope, lambda, type hints, docstrings, generators |
| 5 | Classes | classes, inheritance, dunder methods, `@property`, dataclasses, `Protocol` |

## Day 2 — Working with Data

| # | Topic | Key ideas |
|---|-------|-----------|
| 1 | Errors & logging | try / except / else / finally, custom exceptions, validation, `logging` |
| 2 | Files & formats | `pathlib`, `with`, CSV, JSON, `datetime`, `collections` (Counter, defaultdict) |
| 3 | pandas | DataFrame basics, filter, groupby, merge, missing values, export, one summary chart |
| 4 | Testing | pytest basics, fixtures, testing your own functions |

**Build: Portfolio Analytics CLI.** Load a messy trades CSV, clean it,
compute P&L, top holdings and sector exposure, log and skip bad rows, and
write JSON and CSV reports. Covered by pytest tests.

## Day 3 — APIs & Services

| # | Topic | Key ideas |
|---|-------|-----------|
| 1 | HTTP with httpx | methods, status codes, headers, auth, timeouts, pagination, sync and async |
| 2 | Pydantic | models, validation, nested models, JSON in/out, `pydantic-settings` + `.env` for secrets |
| 3 | Async | `async` / `await`, `asyncio.gather`, `TaskGroup`, when it helps |
| 4 | FastAPI | routes, request / response models, OpenAPI docs, testing with `TestClient` |

**Build: Market Snapshot API.** Call two free public APIs (e.g. FX rates and
a market or news feed) concurrently, validate both with Pydantic, merge them
and serve the result from a FastAPI endpoint, with tests.

## Day 4 — LLMs & Prompting

| # | Topic | Key ideas |
|---|-------|-----------|
| 1 | How LLMs work | tokens, embeddings, attention (intuition), context window, sampling, reasoning models, limits |
| 2 | Calling LLM APIs | messages and roles, streaming, token cost, retries with backoff, provider differences |
| 3 | Prompting & structured output | prompt anatomy, few-shot, decomposition, JSON schema output, Pydantic parsing |
| 4 | Prompt evaluation | small test sets, comparing prompt versions, prompt injection basics |
| 5 | Chat UI | Streamlit chat components and session state |

**Build: Advisor Copilot (v1).** A Streamlit chat app that streams answers,
keeps history, shows token cost, extracts structured client requests into
validated JSON and handles API failures cleanly.

## Day 5 — Agents

| # | Topic | Key ideas |
|---|-------|-----------|
| 1 | Tool calling | tool schemas, executing tools, feeding results back |
| 2 | Agent loop from scratch | plain-Python ReAct loop, step limits, logging every step |
| 3 | Agent patterns | chaining, routing, parallel, orchestrator-worker, evaluator-optimizer; when *not* to use an agent |
| 4 | LangGraph | state, nodes, conditional edges, checkpointing, human approval (interrupts), supervisor pattern |
| 5 | Framework landscape | rebuild one small flow in a second framework (e.g. OpenAI Agents SDK or CrewAI) and compare |

**Build: Research & Report Agent.** A LangGraph supervisor with an analyst
agent (calls the Day 2 analytics code as a tool), a reviewer and a writer,
with a human approval step before the report is final.

## Day 6 — RAG & MCP

| # | Topic | Key ideas |
|---|-------|-----------|
| 1 | Embeddings & vector stores | similarity search, Chroma / pgvector, indexing and querying |
| 2 | RAG pipeline | loading, chunking, hybrid search, re-ranking, citations, "not found" answers |
| 3 | Agentic RAG | retriever as a tool, mixing retrieval with data and API tools |
| 4 | MCP | build a Python MCP server (tools, resources), connect an agent as client |

**Build: Knowledge Assistant.** Index a handful of policy and product
documents, answer with citations, and expose the analytics tools through an
MCP server the agent uses.

## Day 7 — Production & Cloud

| # | Topic | Key ideas |
|---|-------|-----------|
| 1 | Evaluation | golden datasets, LLM-as-judge, RAG metrics, regression runs on prompt changes |
| 2 | Observability & cost | structured logs, tracing (OpenTelemetry, Langfuse / LangSmith), latency and token cost |
| 3 | Security & guardrails | prompt injection defences, PII masking, least-privilege tools, secret handling |
| 4 | Ship it | Dockerfile, health checks, environment config, GitHub Actions CI |
| 5 | Cloud | deploy on one managed AI platform (Azure AI Foundry or AWS Bedrock), using its model hosting, search and evals |

**Capstone: Portfolio Insights Assistant.** Combine the week into one
containerized service: FastAPI + agent + RAG + MCP tools, with an eval
suite, tracing, guardrails and a cloud deployment. Written up in the repo
README with an architecture diagram, design decisions and eval results.

---

## Deliberately left out

These don't earn a slot in a 7-day sprint. They're either picked up along
the way or can be learned when a project needs them.

- Notebooks and notebook practices
- Project structure, requirements.txt and Git basics as standalone topics
- NumPy beyond what pandas needs; Matplotlib beyond one chart
- Deep coverage of more than one agent framework
- Fine-tuning and training models
