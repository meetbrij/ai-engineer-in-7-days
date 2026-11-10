# 7-Day Roadmap

An intensive, breadth-first plan to go from Python to shipping a
production-style AI service in one week. Each day ends with a small build
that uses everything from that day. Expect full days. Seven days gets you
working fluency across the stack; depth comes from building more.

**Principles**

- Scripts only, run with `uv run`. No notebooks.
- One README per day holds all the theory, with short snippets to copy into
  `playground/` and run.
- Practice is small standalone files (problem + tests, run with pytest), with
  worked answers in each day's `solutions/` folder. Day 1 practice is
  LeetCode-style; from Day 2 it's practical engineering tasks.
- Each day's build reuses earlier code, so the week adds up to one system.
- Tooling (uv, ruff, pytest, `.env`) is picked up as we go, not taught as
  separate topics.
- Examples deliberately mix domains (e-commerce, banking, logistics, SaaS,
  support) so the skills stay general.

---

## Day 1 — Python Core

Written for someone who already programs (with JavaScript comparisons).

| Area | Key ideas |
|------|-----------|
| Basics | uv setup, types, casting, truthiness, operators, strings, f-strings, input, PEP 8 with ruff |
| Functions | parameters, defaults, keyword-only, `*args` / `**kwargs`, return values, scope (LEGB), lambda, type hints, docstrings |
| Control flow | `if` / `elif` / `else`, `match`, loops, `range`, `enumerate` / `zip`, break / continue / pass, loop-else, classic patterns |
| Data structures | list, tuple, set, dict, counting and grouping, comprehensions, `sorted(key=)`, nested JSON-like data |
| Functions, part 2 | closures, `nonlocal`, generators, map / filter |
| Classes | classes, inheritance, dunder methods, `@property`, dataclasses |

**Practice:** 22 LeetCode-style problems (FizzBuzz, Two Sum, Valid
Parentheses, Min Stack, LRU Cache, ...).

## Day 2 — Working with Data

| Area | Key ideas |
|------|-----------|
| Errors | try / except / else / finally, custom exception hierarchies, `raise ... from`, collecting validation errors |
| Logging | levels, `getLogger(__name__)`, configure once in `main()`, file handlers |
| Modules and CLIs | modules, packages, `__name__ == "__main__"`, `python -m`, argparse, exit codes |
| Standard library | `datetime` and time zones, `collections`, `itertools` |
| Files and formats | `pathlib`, `with`, CSV, JSON, JSON Lines |
| pandas | load, select, clean, group, merge, pivot, export (pandas 3) |
| Charts | matplotlib bar charts saved to files |
| Testing | parametrize, fixtures, `tmp_path`, `caplog`, `monkeypatch`, `Mock` |

**Practice:** 11 practical tasks (parse money, validate a sign-up, flatten
API JSON, clean a CRM export, pandas reports, write the tests yourself).

**Project: Order Analytics CLI.** Clean a messy e-commerce orders export,
reject and log bad rows, join product and customer data, compute revenue,
profit, top products, category and monthly breakdowns, and write JSON, CSV
and a chart. Comes with a 33-test acceptance suite.

## Day 3 — APIs & Services

| Area | Key ideas |
|------|-----------|
| HTTP | methods, idempotency, status codes, headers, auth, REST, curl |
| httpx | sync and async clients, params, JSON bodies, timeouts, error hierarchy, `MockTransport` for tests |
| Reliability | retries with exponential backoff, jitter and `Retry-After`; pagination generators |
| Secrets and config | env vars, `.env` (git-ignored), pydantic-settings, `SecretStr` |
| Pydantic | models, constraints, validators, aliases, computed fields, JSON Schema |
| Async | `async` / `await`, `gather`, `Semaphore`, `asyncio.timeout`, `TaskGroup` |
| FastAPI | path / query / body params, response models, status codes, `Depends`, overrides, `TestClient` |

**Practice:** 10 tasks (Retry-After parsing, a `get_json` helper, retry with
backoff, pagination, settings, a camelCase order model, parsing JSON out of
an LLM reply, concurrent fetching, a tickets API, dependency injection).

**Project: Trip Planner API.** `GET /trips/{city}` geocodes a city, then
concurrently fetches the weather forecast and the exchange rate from free
public APIs, validates every response, degrades gracefully, and maps errors
to 404 / 422 / 502. 32 offline tests.

## Day 4 — LLMs & Prompting

| Area | Key ideas |
|------|-----------|
| How LLMs work | next-token prediction, tokens, context window, training stages, sampling (temperature, `top_p`, `max_tokens`), reasoning models, limits, choosing a model, cost maths |
| Calling LLMs | chat messages and roles, the OpenAI SDK against Ollama or a cloud provider via `base_url`, `finish_reason`, stateless history, error hierarchy, retries and timeouts |
| Streaming | Server-Sent Events, chunks and deltas, usage on the last chunk, generator wrappers |
| Prompt engineering | prompt anatomy, delimiting input, few-shot, think-then-answer, decomposition, templates, output normalisation |
| Structured output | JSON mode vs schema-constrained output, Pydantic → JSON Schema → Pydantic, the validate-and-repair loop |
| Evals and safety | golden sets, comparing prompt versions, prompt injection and defence in depth |
| Chat UI | Streamlit, `session_state`, `st.write_stream`, `AppTest` |

Snippets and tests use a **fake LLM** (the real SDK talking to a function), so
everything runs offline and for free; one line switches to a real model.

**Practice:** 10 tasks (token and cost budgeting, trimming chat history, a
safe `ask()` wrapper, collecting a stream, model fallback, prompt templates,
a few-shot classifier, schema extraction with repair, an eval harness, an
injection guard).

**Project: Support Ticket Copilot.** A Streamlit app with a streaming support
chat and a ticket-triage tool that returns schema-validated JSON (with a
repair loop), plus a sidebar showing calls, tokens and cost. Runs on Ollama or
any OpenAI-compatible cloud model. 23 offline tests.

## Day 5 — Agents

| # | Topic | Key ideas |
|---|-------|-----------|
| 1 | Tool calling | tool schemas, executing tools, feeding results back |
| 2 | Agent loop from scratch | plain-Python ReAct loop, step limits, logging every step |
| 3 | Agent patterns | chaining, routing, parallel, orchestrator-worker, evaluator-optimizer; when *not* to use an agent |
| 4 | LangGraph | state, nodes, conditional edges, checkpointing, human approval (interrupts), supervisor pattern |
| 5 | Framework landscape | rebuild one small flow in a second framework (e.g. OpenAI Agents SDK or CrewAI) and compare |

**Build: Research & Report Agent.** A LangGraph supervisor with an analyst
agent (calls the Day 2 order analytics code as a tool), a reviewer and a writer,
with a human approval step before the report is final.

## Day 6 — RAG & MCP

| # | Topic | Key ideas |
|---|-------|-----------|
| 1 | Embeddings & vector stores | similarity search, Chroma / pgvector, indexing and querying |
| 2 | RAG pipeline | loading, chunking, hybrid search, re-ranking, citations, "not found" answers |
| 3 | Agentic RAG | retriever as a tool, mixing retrieval with data and API tools |
| 4 | MCP | build a Python MCP server (tools, resources), connect an agent as client |

**Build: Knowledge Assistant.** Index a handful of product manuals and
policy documents, answer with citations, and expose the order analytics
tools through an MCP server the agent uses.

## Day 7 — Production & Cloud

| # | Topic | Key ideas |
|---|-------|-----------|
| 1 | Evaluation | golden datasets, LLM-as-judge, RAG metrics, regression runs on prompt changes |
| 2 | Observability & cost | structured logs, tracing (OpenTelemetry, Langfuse / LangSmith), latency and token cost |
| 3 | Security & guardrails | prompt injection defences, PII masking, least-privilege tools, secret handling |
| 4 | Ship it | Dockerfile, health checks, environment config, GitHub Actions CI |
| 5 | Cloud | deploy on one managed AI platform (Azure AI Foundry or AWS Bedrock), using its model hosting, search and evals |

**Capstone: Store Operations Assistant.** Combine the week into one
containerized service for an online store: answer product and policy
questions (RAG), look up orders and stock (MCP tools), draft refunds that
need human approval (agent + interrupts). FastAPI + agent + RAG + MCP, with an eval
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
