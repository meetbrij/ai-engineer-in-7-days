# Day 7 — Production & Cloud

A demo answers the question you tried. A production system answers
thousands of questions you didn't try, from users you don't know, on a bad
network day, within a budget, without leaking anything, and tells you when
it gets worse. Today is about that gap.

You'll learn how teams **evaluate** LLM systems before and after a change,
**observe** them in production (logs, traces, cost), **protect** them
(guardrails, PII, rate limits), keep them **reliable** (circuit breakers,
caching, fallbacks), **ship** them (health checks, Docker, CI), and run them
on a **cloud** AI platform.

## How to use this page

Same as before: **Try it** snippets go in `playground/scratch.py` and run
from the repo root with `uv run playground/scratch.py`; **Practice** files
are in `practice/`; answers are in `solutions/`.

There's no end-of-day project. Instead, `service/` is a small **reference
service** that puts the day together: a FastAPI app with health checks,
JSON logs, PII redaction and rate limiting, plus a Dockerfile, a Compose
file and a CI workflow. Read it, run it, and copy its patterns into your
capstone project.

## Contents

1. [Setup](#1-setup)
2. [From demo to production](#2-from-demo-to-production)
3. [Evaluation](#3-evaluation)
4. [Observability: logs, traces, cost](#4-observability-logs-traces-cost)
5. [Security and guardrails](#5-security-and-guardrails)
6. [Reliability and performance](#6-reliability-and-performance)
7. [Ship it: health checks, Docker, CI](#7-ship-it-health-checks-docker-ci)
8. [Cloud AI platforms](#8-cloud-ai-platforms)
9. [Running it: LLMOps](#9-running-it-llmops)
10. [Day 7 checklist](#10-day-7-checklist)

---

## 1. Setup

```bash
uv sync            # adds opentelemetry-sdk
```

The snippets use Day 6's `fake_llm.py`, which is already in your
`playground/`. If not: `cp day6_agents_and_mcp/fake_llm.py playground/`.

For section 7 you need **Docker** (Docker Desktop on a Mac or Windows, or
Docker Engine on Linux). Everything else runs offline.

---

## 2. From demo to production

| Question | Demo | Production |
|----------|------|-----------|
| Is it good? | "it worked when I tried it" | a golden dataset, scored on every change, with a pass threshold |
| What happened? | `print()` | structured logs, a trace per request, dashboards |
| What does it cost? | "a few cents" | tokens and cost per request, per user, per feature, with alerts |
| Is it safe? | trusted input | prompt injection, PII, abuse, least-privilege tools |
| Is it up? | it runs on my laptop | health checks, timeouts, retries, fallbacks, rate limits |
| How do I change it? | edit and rerun | prompts and models versioned, CI with eval gates, gradual rollout |

None of these are AI-specific ideas. They're what any bank or SaaS company
already does for a payment service. What's new is that the component in the
middle is **non-deterministic**, can be **talked into things**, and is
**billed per token**.

---

## 3. Evaluation

Day 4 introduced golden sets for one prompt. In production, evaluation is a
system:

```text
offline (before shipping)                      online (in production)
golden dataset ──> run the app ──> score       sample real traffic ──> score ──> dashboards and alerts
       │                              │                                  │
       └──── add failures you find <──┴──── user feedback, incidents <───┘
```

### What to score

| Scorer | Good for | Example |
|--------|---------|---------|
| **Code checks** | anything with a precise answer | valid JSON, correct label, cites a real source, under 200 words, no email address in the output |
| **Reference comparison** | answers with a known right answer | the extracted amount equals the golden amount |
| **LLM-as-judge** | open-ended text: is it faithful, relevant, polite, complete? | "does every claim in the answer appear in the sources? yes/no" |
| **Human review** | creating labels, checking the judge, high-stakes cases | a domain expert labels 100 answers |

Use code checks wherever you can (cheap, fast, deterministic), and LLM
judges where you must.

### LLM-as-judge, done properly

A judge is a prompt like any other, so it needs the same care:

- **One criterion per judge.** "Is the answer faithful to the sources?" is
  scoreable. "Is the answer good?" is not.
- **Binary or a small scale, with definitions.** Pass/fail, or 1–5 where each
  number is described. Vague scales drift.
- **Ask for the reason first, then the verdict** (structured output with
  `reason` before `passed`), so the verdict follows from the reasoning.
- **Give it the evidence**: the question, the sources, the answer, and a
  reference answer if you have one.
- **Know its biases**: judges prefer longer answers, the first option in a
  comparison, and text written in their own style. Randomise order, and use
  a different (often stronger) model than the one being judged.
- **Validate the judge** against human labels before trusting it (practice
  p02). A judge that agrees with your experts 60% of the time is noise.

> **Try it**: a faithfulness judge

```python
import json

from fake_llm import fake_client

JUDGE_PROMPT = """You check whether an answer is supported by the sources.
Pass only if EVERY factual claim in the answer appears in the sources.
Reply in JSON: {"reason": "...", "passed": true/false}"""

cases = [
    {"sources": "Refunds take 5 business days.", "answer": "Refunds take 5 business days."},
    {"sources": "Refunds take 5 business days.", "answer": "Refunds take 2 days, and shipping is free."},
]
client = fake_client([
    '{"reason": "The only claim matches the sources.", "passed": true}',
    '{"reason": "2 days contradicts the sources; free shipping is not mentioned.", "passed": false}',
])

results = []
for case in cases:
    reply = client.chat.completions.create(
        model="judge-model",
        temperature=0,
        response_format={"type": "json_object"},
        messages=[
            {"role": "system", "content": JUDGE_PROMPT},
            {"role": "user", "content": f"<sources>{case['sources']}</sources>\n<answer>{case['answer']}</answer>"},
        ],
    )
    verdict = json.loads(reply.choices[0].message.content)
    results.append(verdict["passed"])
    print("PASS" if verdict["passed"] else "FAIL", "-", verdict["reason"])

print(f"faithfulness: {sum(results)}/{len(results)} = {sum(results) / len(results):.0%}")
```

<details><summary>Output</summary>

```text
PASS - The only claim matches the sources.
FAIL - 2 days contradicts the sources; free shipping is not mentioned.
faithfulness: 1/2 = 50%
```
</details>

### RAG and agent metrics

Score the **parts**, not only the final answer, so you know where it broke:

| Stage | Metric | Question |
|-------|--------|----------|
| Retrieval | hit rate@k, recall@k, MRR (Day 5), context precision | did we find the right chunks, and rank them high? |
| Generation | **faithfulness** (groundedness) | is every claim supported by the retrieved chunks? |
| Generation | **answer relevance** | does it answer the question that was asked? |
| Generation | correctness | does it match the reference answer? |
| Agents | tool choice, argument validity, trajectory, task completion, steps and cost per task | did it take a sensible path? |

Libraries such as **Ragas** and **DeepEval** implement these metrics, and
tracing platforms (**Langfuse**, **LangSmith**, **Arize Phoenix**,
**Braintrust**) run them on datasets and on live traces. They're worth
using once you understand what each metric measures; you'll build the core
ones yourself in practice p01–p04.

### Regression runs: evals as a gate

Every change to a prompt, model, retriever, chunking or tool can make some
cases better and others worse. So run the eval suite on every change and
**compare with the baseline**:

- Gate on the **overall score** with a tolerance (e.g. "may not drop more
  than 2 points"), because LLM outputs vary run to run.
- Gate on **critical cases**: some cases (a refund limit, a safety refusal,
  a compliance rule) must never regress, whatever the average does.
- Reduce noise: temperature 0, the same judge model, and for flaky cases
  several runs averaged.
- Track **cost and latency** per version too. A 1% quality gain for 3× the
  cost is usually a regression.

A small suite (30–100 cases, code checks plus a few judges) runs on every
pull request; a large one runs nightly.

> **Practice**
>
> - `p01_llm_judge.py`: a judge with a rubric and structured output, and a pass rate
> - `p02_judge_agreement.py`: validate a judge against human labels (accuracy, Cohen's kappa)
> - `p03_regression_gate.py`: compare a candidate with the baseline and block regressions
> - `p04_rag_metrics.py`: context precision, context recall and a citation check

---

## 4. Observability: logs, traces, cost

When a user says "the bot gave me a wrong refund amount yesterday", you need
to find that request and see exactly what happened: the prompt, the
retrieved chunks, every tool call, the model's reply, the tokens and the
time each step took. That's **observability**, in three layers:

| Layer | What | LLM-specific additions |
|-------|------|------------------------|
| **Logs** | events, one JSON object per line, with a request id | model, prompt version, tokens, finish_reason, guardrail decisions |
| **Metrics** | numbers over time: rate, errors, latency percentiles | tokens and cost per request/user/feature, cache hit rate, eval scores |
| **Traces** | one request as a tree of timed **spans** | a span per LLM call, retrieval and tool call, with inputs and outputs |

### Structured logs

Day 2 used `logging` with text lines. In production, log **JSON**: log
platforms (CloudWatch, Azure Monitor, Datadog, Loki, Elastic) parse it, so
you can search `request_id = "r-42"` or chart `tokens_out` by model.
A **request id** (also called a correlation id) on every line ties together
everything one request did; `contextvars` carries it through the code (and
across `await`) without passing it to every function.

> **Try it**

```python
import contextvars
import json
import logging
import sys

request_id = contextvars.ContextVar("request_id", default="-")


class JsonFormatter(logging.Formatter):
    def __init__(self, include_time: bool = True):
        super().__init__()
        self.include_time = include_time

    def format(self, record: logging.LogRecord) -> str:
        entry = {"level": record.levelname, "logger": record.name, "message": record.getMessage(),
                 "request_id": request_id.get()}
        if self.include_time:
            entry["ts"] = self.formatTime(record)
        entry.update(getattr(record, "fields", {}))  # structured extras
        return json.dumps(entry)


handler = logging.StreamHandler(sys.stdout)
handler.setFormatter(JsonFormatter(include_time=False))  # keep the time in real code
log = logging.getLogger("support_bot")
log.addHandler(handler)
log.setLevel(logging.INFO)

request_id.set("r-42")
log.info("llm call", extra={"fields": {"model": "qwen3:8b", "tokens_in": 812, "tokens_out": 96, "ms": 1430}})
log.warning("guardrail blocked output", extra={"fields": {"rule": "pii_email"}})
```

<details><summary>Output</summary>

```text
{"level": "INFO", "logger": "support_bot", "message": "llm call", "request_id": "r-42", "model": "qwen3:8b", "tokens_in": 812, "tokens_out": 96, "ms": 1430}
{"level": "WARNING", "logger": "support_bot", "message": "guardrail blocked output", "request_id": "r-42", "rule": "pii_email"}
```
</details>

Never log secrets, and think before logging prompts and answers in full:
they contain whatever users typed. Redact PII first (section 5), and keep
full payloads only where access is controlled and retention is limited.

### Traces with OpenTelemetry

**OpenTelemetry** (OTel) is the vendor-neutral standard for traces, metrics
and logs: you instrument your code once and send the data to any backend
(Jaeger, Grafana Tempo, Datadog, Azure Monitor, AWS X-Ray, Langfuse,
Arize Phoenix...). Its **GenAI semantic conventions** define standard
attribute names for LLM calls, so every tool understands them:

| Attribute | Example |
|-----------|---------|
| `gen_ai.operation.name` | `chat`, `embeddings`, `execute_tool` |
| `gen_ai.provider.name` | `openai`, `aws.bedrock`, `ollama` |
| `gen_ai.request.model` / `gen_ai.response.model` | `qwen3:8b` |
| `gen_ai.usage.input_tokens` / `gen_ai.usage.output_tokens` | `812` / `96` |
| `gen_ai.response.finish_reasons` | `["stop"]` |
| `gen_ai.tool.name` | `get_order` |

Span names follow `"{operation} {model}"`, e.g. `chat qwen3:8b`. The GenAI
conventions are still marked "development" and change between releases, so
check the current spec, and prefer an instrumentation library that tracks it.

> **Try it**: spans for one request (an in-memory exporter, so we can print them)

```python
import json

from fake_llm import fake_client
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter

exporter = InMemorySpanExporter()  # in production: an OTLP exporter to your backend
provider = TracerProvider()
provider.add_span_processor(SimpleSpanProcessor(exporter))
trace.set_tracer_provider(provider)
tracer = trace.get_tracer("support_bot")

client = fake_client(["Your order has shipped."])


def answer(question: str) -> str:
    with tracer.start_as_current_span("handle_question") as root:
        root.set_attribute("app.question_chars", len(question))
        with tracer.start_as_current_span("execute_tool get_order") as span:
            span.set_attribute("gen_ai.operation.name", "execute_tool")
            span.set_attribute("gen_ai.tool.name", "get_order")
            order = {"id": "ORD-1001", "status": "shipped"}
        with tracer.start_as_current_span("chat qwen3:8b") as span:
            reply = client.chat.completions.create(
                model="qwen3:8b",
                messages=[{"role": "user", "content": f"{question}\n{json.dumps(order)}"}],
            )
            span.set_attribute("gen_ai.operation.name", "chat")
            span.set_attribute("gen_ai.request.model", "qwen3:8b")
            span.set_attribute("gen_ai.usage.input_tokens", reply.usage.prompt_tokens)
            span.set_attribute("gen_ai.usage.output_tokens", reply.usage.completion_tokens)
            span.set_attribute("gen_ai.response.finish_reasons", [reply.choices[0].finish_reason])
        return reply.choices[0].message.content


print(answer("Where is ORD-1001?"))
for span in exporter.get_finished_spans():  # children finish first
    parent = "root" if span.parent is None else "child"
    attrs = {k: v for k, v in span.attributes.items() if k.startswith("gen_ai.usage")}
    print(f"{parent:<5} {span.name:<24} {attrs}")
```

<details><summary>Output</summary>

```text
Your order has shipped.
child execute_tool get_order   {}
child chat qwen3:8b            {'gen_ai.usage.input_tokens': 18, 'gen_ai.usage.output_tokens': 5}
root  handle_question          {}
```
</details>

In a real app you rarely write these spans by hand. Instrumentation
libraries (OpenLLMetry, OpenInference, the Langfuse and LangSmith SDKs,
LangGraph's built-in tracing) create them for the OpenAI SDK, LangGraph,
vector stores and HTTP calls automatically. Writing a few by hand once shows
you what those libraries produce, and lets you add your own business spans
(`handle_question`, `rerank`, `guardrail_check`).

### Cost and latency

Track per request, then aggregate by model, feature, user and prompt
version:

- **Tokens in/out and cost** (Day 4's maths). Alert on spend per day and on
  outliers: one runaway agent loop can cost more than a day of normal
  traffic.
- **Latency percentiles**, not averages: p50 is the typical user, p95 and
  p99 are the unhappy ones. For chat, also **time to first token**.
- **Error and refusal rates**, `finish_reason="length"` rate, guardrail
  blocks, cache hit rate, steps per agent run.

> **Practice**
>
> - `p05_json_logging.py`: a JSON log formatter with request ids and secret redaction
> - `p06_otel_tracing.py`: trace an LLM call and its tool calls with GenAI attributes
> - `p07_cost_latency_report.py`: cost, p50/p95 latency and error rate per model, with a budget alert

---

## 5. Security and guardrails

The **OWASP Top 10 for LLM Applications** (2025) is the standard checklist,
and a good way to structure a security review:

| # | Risk | Main defences (where you learned them) |
|---|------|----------------------------------------|
| LLM01 | Prompt injection (direct and indirect) | delimit untrusted text, constrain outputs, least privilege (Days 4, 6) |
| LLM02 | Sensitive information disclosure | PII redaction, access-controlled retrieval, no secrets in prompts (Day 5, below) |
| LLM03 | Supply chain | pin and review models, packages and MCP servers (Day 6) |
| LLM04 | Data and model poisoning | control what gets indexed or used for fine-tuning; review sources |
| LLM05 | Improper output handling | treat model output as untrusted input: validate, escape, never `eval` it |
| LLM06 | Excessive agency | minimal tools, approval for side effects, budgets (Day 6) |
| LLM07 | System prompt leakage | assume the system prompt is public; keep secrets and rules that matter in code |
| LLM08 | Vector and embedding weaknesses | tenant/permission filters at query time, poisoned documents (Day 5) |
| LLM09 | Misinformation | grounding, citations, "I don't know", evals for faithfulness (Days 5, 7) |
| LLM10 | Unbounded consumption | rate limits, token budgets, timeouts, max steps (Day 6, below) |

### Guardrails

**Guardrails** are checks that run before and after the model, in code:

```text
user input ──> [input guards] ──> LLM ──> [output guards] ──> user
               size limits             schema / JSON valid
               rate limit              PII and secrets in output
               injection heuristics    groundedness / citations
               topic / policy filter   toxicity / policy filter
               PII redaction           allowed actions only
```

- Cheap checks first (length, regex, schema), model-based checks second
  (a small classifier or a moderation model such as Llama Guard, or a
  provider service such as Amazon Bedrock Guardrails or Azure AI Content
  Safety).
- Decide per guard: **block**, **redact and continue**, or **flag for
  review**. Log every decision (with the rule name, not the sensitive text).
- Libraries such as Guardrails AI and NVIDIA NeMo Guardrails package common
  checks. As with agent frameworks, understand the checks before adopting one.

### PII redaction

Before text goes to a cloud model or into logs, replace personal data with
placeholders, and (if you need to) put the real values back in the answer:

> **Try it**

```python
import re

PATTERNS = {
    "EMAIL": re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+"),
    "PHONE": re.compile(r"\+?\d[\d -]{8,}\d"),
}


def redact(text: str) -> tuple[str, dict[str, str]]:
    mapping: dict[str, str] = {}
    for label, pattern in PATTERNS.items():
        for n, value in enumerate(dict.fromkeys(pattern.findall(text)), start=1):
            placeholder = f"[{label}_{n}]"
            mapping[placeholder] = value
            text = text.replace(value, placeholder)
    return text, mapping


safe, mapping = redact("Hi, I'm asha.k@example.com, call me on +91 98765 43210 about my refund.")
print(safe)
print(mapping)

reply = "We'll email [EMAIL_1] once the refund is processed."  # what the model wrote
for placeholder, value in mapping.items():
    reply = reply.replace(placeholder, value)
print(reply)
```

<details><summary>Output</summary>

```text
Hi, I'm [EMAIL_1], call me on [PHONE_1] about my refund.
{'[EMAIL_1]': 'asha.k@example.com', '[PHONE_1]': '+91 98765 43210'}
We'll email asha.k@example.com once the refund is processed.
```
</details>

Regexes catch structured PII (emails, phone numbers, card numbers, IDs).
Names and addresses need a model-based detector such as Microsoft
Presidio or a cloud PII service. Practice p08 adds card numbers with a
checksum, so order numbers aren't mistaken for cards.

### Secrets and abuse

- Secrets live in environment variables or a **secret manager** (AWS
  Secrets Manager, Azure Key Vault, GCP Secret Manager), loaded with
  pydantic-settings and `SecretStr` (Day 3). Never in code, prompts, logs or
  Docker images.
- **Rate-limit per user** (requests per minute) and set a **token budget**
  per user and per day. LLM endpoints are expensive to call, so they're a
  target for abuse (OWASP LLM10).

> **Practice**
>
> - `p08_pii_redaction.py`: reversible redaction of emails, phone numbers and Luhn-valid card numbers
> - `p09_rate_limiter.py`: a per-user token bucket plus a daily token budget, with an injectable clock

---

## 6. Reliability and performance

Model APIs time out, rate-limit and have outages. Design for it:

| Technique | What it does | Notes |
|-----------|-------------|-------|
| **Timeouts** | never wait forever | set on every client (Day 4); shorter for interactive paths |
| **Retries with backoff** | ride out short blips | the OpenAI SDK retries 429/5xx; don't retry 400s (Day 3) |
| **Fallback models** | a second model or provider when the first fails | Day 4 p05; check the fallback passes your evals too |
| **Circuit breaker** | after N failures, stop calling for a while and fail fast | protects users from waiting and the provider from a retry storm |
| **Caching** | identical request → stored answer | exact-match cache keyed by a hash of model + messages + params; semantic caches match similar questions but can return wrong answers |
| **Provider prompt caching** | the provider reuses a long, unchanged prompt prefix | big savings for long system prompts or documents; put the stable part first |
| **Streaming** | show tokens as they arrive | better perceived latency (Day 4) |
| **Smaller models** | a cheap model for easy steps | routing (Day 6); measure with evals |
| **Async and batching** | parallel independent calls; batch APIs for offline jobs | batch APIs are often much cheaper for non-urgent work |

A **circuit breaker** has three states:

```text
CLOSED ──(N failures in a row)──> OPEN ──(cool-down passed)──> HALF-OPEN
  ^                                 │ fail fast, no calls         │ let one trial call through
  └──────────(trial succeeds)───────┴───────(trial fails)─────────┘ back to OPEN
```

> **Practice**
>
> - `p10_circuit_breaker.py`: a circuit breaker and a TTL response cache with an injectable clock

---

## 7. Ship it: health checks, Docker, CI

### Configuration

Follow the **twelve-factor** rule: the same build runs everywhere, and
everything that differs between environments comes from **environment
variables** (Day 3's pydantic-settings): model name, base URL, API key, rate
limits, log level. No `if env == "prod"` in code.

### Health checks

Platforms (Kubernetes, ECS, Azure Container Apps, Docker Compose) poll your
service to decide whether to restart it or send it traffic:

| Endpoint | Question | Should check |
|----------|----------|--------------|
| `/health` (liveness) | is the process alive? | nothing external. If it fails, the platform restarts the container |
| `/ready` (readiness) | can it serve requests right now? | its dependencies: model endpoint reachable, vector store loaded. If it fails, traffic goes elsewhere until it recovers |

Keep `/health` trivial: if it checked the model provider, a provider outage
would make the platform restart every container in a loop.

> **Try it**

```python
from collections.abc import Callable

from fastapi import FastAPI
from fastapi.responses import JSONResponse
from fastapi.testclient import TestClient


def create_app(checks: dict[str, Callable[[], bool]]) -> FastAPI:
    app = FastAPI()

    @app.get("/health")
    def health() -> dict:
        return {"status": "ok"}

    @app.get("/ready")
    def ready() -> JSONResponse:
        results = {}
        for name, check in checks.items():
            try:
                results[name] = "ok" if check() else "failing"
            except Exception:
                results[name] = "failing"
        ok = all(v == "ok" for v in results.values())
        return JSONResponse({"ready": ok, "checks": results}, status_code=200 if ok else 503)

    return app


model_up = True
client = TestClient(create_app({"model": lambda: model_up, "index": lambda: True}))
print(client.get("/health").json())
print(client.get("/ready").status_code, client.get("/ready").json())
model_up = False
print(client.get("/ready").status_code, client.get("/ready").json())
```

<details><summary>Output</summary>

```text
{'status': 'ok'}
200 {'ready': True, 'checks': {'model': 'ok', 'index': 'ok'}}
503 {'ready': False, 'checks': {'model': 'failing', 'index': 'ok'}}
```
</details>

### The reference service

`day7_production_and_cloud/service/` is a small FastAPI app that applies
this day's practices around one endpoint, `POST /ask`:

```text
service/
├── support_service/
│   ├── config.py      Settings from SERVICE_* env vars
│   ├── logs.py        JSON logs with a request id
│   ├── guards.py      PII redaction, per-user rate limit and token budget
│   └── main.py        /health, /ready, /version, /ask; request ids, timing, token usage
├── tests/             offline tests with a fake model server
├── pyproject.toml     its own dependencies, locked in uv.lock
├── Dockerfile         multi-stage build with uv, non-root user, health check
├── compose.yaml       the service plus Ollama
└── ci.yml             a GitHub Actions workflow: lint, tests, Docker build
```

Run its tests like any other: `uv run pytest day7_production_and_cloud/service`.
Its own README walks through what happens on each request.

### Docker

A container image packages your code, its dependencies and the Python
runtime, so it runs the same on your laptop, in CI and in the cloud.
The service's `Dockerfile` follows current practice for Python and uv:

```dockerfile
# --- build stage: install dependencies with uv -------------------------------
FROM python:3.12-slim AS build
COPY --from=ghcr.io/astral-sh/uv:0.11 /uv /usr/local/bin/uv
WORKDIR /app
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy UV_PYTHON_DOWNLOADS=never
# Dependencies first: this layer is cached until pyproject.toml or uv.lock change.
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev --no-install-project
COPY support_service ./support_service

# --- runtime stage: just Python, the virtualenv and the code ------------------
FROM python:3.12-slim
RUN useradd --create-home --uid 10001 appuser
WORKDIR /app
COPY --from=build /app /app
ENV PATH="/app/.venv/bin:$PATH" PYTHONUNBUFFERED=1
USER appuser
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=3s --start-period=10s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health', timeout=2)"
CMD ["uvicorn", "support_service.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

Why it looks like this:

- **Two stages**: the first installs dependencies, the second copies only the
  result. The final image has no compilers or package manager.
- **Dependencies before code**: Docker caches layers, so changing `support_service/`
  doesn't reinstall every package.
- `--frozen` installs exactly what's in `uv.lock`: the image gets the same
  versions your tests ran against.
- A **non-root user**, and **no secrets** in the image: they arrive as
  environment variables at run time.

> **Try it live** (needs Docker)

```bash
cd day7_production_and_cloud/service
docker compose up --build          # the service on :8000, plus Ollama
curl localhost:8000/health
curl -X POST localhost:8000/ask -H 'content-type: application/json' \
     -H 'x-user-id: asha' -d '{"question": "What is a refund window?"}'
```

The first run pulls Ollama and the model, which takes a few minutes. On a
Mac, Docker can't use the GPU, so the model is slow in a container; the
Compose file's comments show how to point the service at the Ollama app
running natively instead.

### CI with GitHub Actions

**Continuous integration** runs your checks on every push and pull request,
so broken code never reaches `main`. `service/ci.yml` is a workflow you can
copy into a repo's `.github/workflows/` folder:

```yaml
name: ci

on:
  push:
    branches: [main]
  pull_request:

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: astral-sh/setup-uv@v6
      - run: uv sync --frozen
      - run: uv run ruff check . && uv run ruff format --check .
      - run: uv run pytest -q
      # The eval gate (README section 3). It needs a model, so it reads an
      # API key from the repository's secrets:
      # - run: uv run python evals/run.py --min-score 0.85
      #   env:
      #     SERVICE_API_KEY: ${{ secrets.SERVICE_API_KEY }}

  docker:
    needs: test
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - run: docker build -t support-service:${{ github.sha }} .
      # Deploying would follow: log in to your cloud's registry, push the
      # image, and update the service (ideally staging first).
```

Add the **eval gate** as a separate job: it needs a model (a cloud API key
stored as a GitHub **secret**, or a small local model), costs money and
takes minutes, so teams often run a small suite on pull requests and the
full suite nightly. Then **deploy** from `main`: push the image to a
registry and update the cloud service, ideally to a staging environment
first.

> **Practice**
>
> - `p11_health_service.py`: liveness, readiness with timeouts, and a version endpoint

---

## 8. Cloud AI platforms

You don't need a cloud platform to run what you built this week: an
OpenAI-compatible model API plus a container host is enough. The platforms
earn their place by bundling what enterprises need around the model:

| Need | AWS | Microsoft Azure | Google Cloud |
|------|-----|-----------------|--------------|
| Models behind one API | **Amazon Bedrock** (Anthropic, Meta, Mistral, Amazon Nova, OpenAI open-weight models and more) | **Microsoft Foundry** (formerly Azure AI Foundry): OpenAI models plus many others | **Vertex AI** (Gemini plus partner and open models) |
| Managed RAG | Bedrock Knowledge Bases | Azure AI Search | Vertex AI Search / RAG Engine |
| Guardrails | Bedrock Guardrails | Azure AI Content Safety | model safety settings, Model Armor |
| Agents | Bedrock AgentCore | Foundry Agent Service | Vertex AI Agent Engine |
| Evaluation | Bedrock evaluations | Foundry evaluations | Vertex AI evaluation service |
| Run your container | App Runner, ECS Fargate, Lambda | Azure Container Apps, App Service | Cloud Run |
| Secrets, identity, network | Secrets Manager, IAM, VPC endpoints | Key Vault, Entra ID, private endpoints | Secret Manager, IAM, VPC-SC |

What matters most for enterprise and banking use:

- **Data stays in your account and region**, isn't used to train models,
  and travels over private networking. This is usually why a bank uses
  Bedrock or Foundry instead of calling a model provider directly.
- **Identity instead of API keys**: the container's cloud role is allowed
  to call the model, so there's no key to leak.
- **Quotas and provisioned capacity**: tokens per minute are limited per
  account and region; plan capacity like any other resource.

Both Foundry and Bedrock offer **OpenAI-compatible** chat endpoints for many
of their models, so Day 4's code often moves with only `base_url`,
credentials and model name changing. Their native SDKs (`boto3`'s Converse
API, Azure's SDKs) expose the platform-specific features. Check the current
docs for which models each endpoint supports.

A sensible first cloud deployment of the reference service:

1. Push the image to the platform's registry (ECR / ACR / Artifact Registry).
2. Run it on the simplest container service (App Runner / Container Apps /
   Cloud Run) with `/health` as the health check.
3. Give it a managed identity allowed to call the model service, and
   secrets from the secret manager.
4. Point `SERVICE_BASE_URL` and `SERVICE_MODEL` at the platform's model
   endpoint, run your eval suite against it, then switch traffic.

---

## 9. Running it: LLMOps

Shipping is the start. The work that keeps an LLM system good:

- **Version everything that changes behaviour**: prompts (in Git, with an id
  logged on every request), model names and versions, retrieval settings,
  tool definitions. "Which prompt produced this answer?" must have an answer.
- **Model upgrades are migrations.** Providers retire models on a schedule.
  Treat a new model like a new dependency: run the eval suite, compare cost
  and latency, roll out gradually.
- **Gradual rollout**: shadow mode (run the new version silently and
  compare), then a small percentage of traffic, then everyone. Keep the old
  version ready for rollback.
- **Close the loop**: user feedback (thumbs up/down, edits, escalations) and
  incidents become new golden cases, so the same failure is caught next time.
- **Watch for drift**: users ask new kinds of questions, documents change,
  the provider updates a model. Online evals on sampled traffic, and alerts
  when scores, refusal rates or costs move.
- **Ownership**: someone is on call for the service, and someone owns the
  eval set and the prompts, just like any other production system.

### Production readiness checklist

- [ ] Golden dataset with code checks and a validated judge; eval gate in CI
- [ ] Structured logs with request ids; traces for LLM, retrieval and tool calls
- [ ] Cost, latency (p50/p95) and error dashboards with budget alerts
- [ ] Input and output guardrails; PII redaction before logs and third-party models
- [ ] Least-privilege tools, approval for side effects, per-user rate limits and budgets
- [ ] Timeouts, retries, fallback model, circuit breaker
- [ ] Secrets in a secret manager; non-root container; health and readiness checks
- [ ] Prompts and model versions tracked; rollback plan; owner and on-call

---

## 10. Day 7 checklist

- [ ] Explain the difference between offline and online evaluation, and when to use code checks, judges and humans
- [ ] Write an LLM judge for one criterion, and validate it against human labels with Cohen's kappa
- [ ] Compare a candidate with a baseline and block regressions, including on critical cases
- [ ] Measure context precision, context recall and faithfulness for a RAG system
- [ ] Emit JSON logs with request ids, and never log secrets or raw PII
- [ ] Trace an LLM request with OpenTelemetry spans and GenAI attributes
- [ ] Report cost, p50/p95 latency and error rate per model
- [ ] Walk through the OWASP Top 10 for LLM applications and name a defence for each
- [ ] Redact PII reversibly; rate-limit users and cap token budgets
- [ ] Explain timeouts, retries, fallbacks, circuit breakers and caching, and implement a circuit breaker
- [ ] Add liveness and readiness endpoints, and explain what each should check
- [ ] Build a multi-stage Docker image with uv, run it with Compose, and run lint, tests and a Docker build in GitHub Actions
- [ ] Describe what Bedrock, Foundry and Vertex AI add, and outline a first cloud deployment
- [ ] All 11 practice files pass, and the reference service's tests are green
