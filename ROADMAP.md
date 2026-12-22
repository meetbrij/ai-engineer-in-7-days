# 7-Day Roadmap

An intensive, breadth-first plan to go from Python to shipping a
production-style AI service in one week. Each day ends with practice files,
and most days with a small project that uses everything from that day.
Expect full days. Seven days gets you working fluency across the stack;
depth comes from building more.

**Principles**

- Scripts only, run with `uv run`. No notebooks.
- One README per day holds all the theory, with short snippets to copy into
  `playground/` and run.
- Practice is small standalone files (problem + tests, run with pytest), with
  worked answers in each day's `solutions/` folder. Day 1 practice is
  LeetCode-style; from Day 2 it's practical engineering tasks.
- Days 2, 3, 4 and 6 end with a small project that reuses earlier code.
  Days 5 and 7 are practice only: their skills go into a separate capstone
  project (a full RAG + agents application) built alongside the course.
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

## Day 5 — RAG

| # | Topic | Key ideas |
|---|-------|-----------|
| 1 | Embeddings | what a vector is, cosine similarity, embedding models (local and cloud), cost and dimensions |
| 2 | Vector stores | Chroma / pgvector, indexing, metadata filters, querying |
| 3 | Ingestion | loading documents, chunking strategies (size, overlap, structure-aware), keeping source metadata |
| 4 | Retrieval quality | hybrid search (keyword + vector), re-ranking, top-k, retrieval metrics (hit rate, MRR) |
| 5 | Grounded answers | stuffing context into the prompt, citations, "not found" answers, hallucination checks |

**Practice:** 9 tasks (cosine top-k with NumPy, word chunking with overlap,
structure-aware Markdown chunking, an in-memory vector index with filters and
upserts, BM25, weighted Reciprocal Rank Fusion, retrieval metrics, batched
and cached embeddings, grounded answers with validated citations). No
end-of-day project: together the practice files are a retrieval pipeline,
and the full RAG build is the separate capstone project.

## Day 6 — Agents & MCP

| # | Topic | Key ideas |
|---|-------|-----------|
| 1 | Tool calling | tool schemas, executing tools, feeding results back |
| 2 | Agent loop from scratch | plain-Python ReAct loop, step limits, logging every step |
| 3 | Agent patterns | chaining, routing, parallel, orchestrator-worker, evaluator-optimizer; when *not* to use an agent |
| 4 | Agentic RAG | the Day 5 retriever as a tool, mixing retrieval with data and API tools |
| 5 | LangGraph | state, nodes, conditional edges, checkpointing, human approval (interrupts), supervisor pattern |
| 6 | MCP | build a Python MCP server (tools, resources), connect an agent as client |
| 7 | Framework landscape | rebuild one small flow in a second framework (e.g. OpenAI Agents SDK or CrewAI) and compare |

**Practice:** 10 tasks (a tool schema from a function signature, a tool
registry with validation, the agent loop, a structured-output router, an
evaluator-optimizer loop, parallel tool calls with timeouts, an approval
gate with budgets and an audit log, a LangGraph workflow with human
approval, an MCP server, MCP tools in your own agent).

**Project: Research & Report Agent.** An analyst agent answers a business
question with sales-analytics tools served by your own MCP server, a writer
drafts a short report, a reviewer checks every number against the findings
and sends it back for revision, and a human approves before anything is
published. LangGraph wires it together with a checkpointer and an interrupt.
33 offline tests.

## Day 7 — Production & Cloud

| # | Topic | Key ideas |
|---|-------|-----------|
| 1 | Evaluation | golden datasets, LLM-as-judge, RAG metrics, regression runs on prompt changes |
| 2 | Observability & cost | structured logs, tracing (OpenTelemetry, Langfuse / LangSmith), latency and token cost |
| 3 | Security & guardrails | prompt injection defences, PII masking, least-privilege tools, secret handling |
| 4 | Ship it | Dockerfile, health checks, environment config, GitHub Actions CI |
| 5 | Cloud | managed AI platforms (Amazon Bedrock, Microsoft Foundry, Vertex AI): model hosting, search, guardrails, evals; a first container deployment |

**Practice:** 11 tasks (an LLM judge with a rubric, judge agreement with
Cohen's kappa, a regression gate, RAG context and citation metrics, JSON
logging, OpenTelemetry tracing, a cost and latency report, PII redaction, a
rate limiter with token budgets, a circuit breaker and cache, health and
readiness endpoints).

**Reference service** (not a project to build): a FastAPI endpoint with
JSON logs, PII redaction, rate limits, health checks, a multi-stage
Dockerfile, a Compose file with Ollama and a GitHub Actions workflow.

No end-of-day capstone: these skills are applied to the separate capstone
project (containerise it, add evals, tracing and guardrails, deploy it).

---

## Deliberately left out

These don't earn a slot in a 7-day sprint. They're either picked up along
the way or can be learned when a project needs them.

- Notebooks and notebook practices
- Project structure, requirements.txt and Git basics as standalone topics
- NumPy beyond what pandas needs; Matplotlib beyond one chart
- Deep coverage of more than one agent framework
- Fine-tuning and training models
