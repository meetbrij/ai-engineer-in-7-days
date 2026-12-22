# Reference service: a production-style LLM endpoint

A small FastAPI service that applies Day 7's practices around one endpoint,
`POST /ask`. It's not a project to build: read it after the practice files,
run it, and copy its patterns into your own services.

```text
service/
├── pyproject.toml, uv.lock     its own dependencies (what the Docker image installs)
├── support_service/
│   ├── config.py               Settings from SERVICE_* environment variables
│   ├── logs.py                 JSON logs with a request id on every line
│   ├── guards.py               PII redaction and per-user limits
│   └── main.py                 the app: middleware, /health, /ready, /version, /ask
├── tests/test_service.py       13 offline tests with a fake model server
├── Dockerfile                  multi-stage build with uv, non-root user, health check
├── .dockerignore
├── compose.yaml                the service plus Ollama
└── ci.yml                      a GitHub Actions workflow: lint, tests, Docker build
```

## What happens on `POST /ask`

1. **Middleware** takes `X-Request-ID` from the request (or makes one), puts
   it in a context variable so every log line carries it, times the request,
   and returns the id in the response headers.
2. **Size limit**: questions over `SERVICE_MAX_QUESTION_CHARS` get `413`.
3. **Per-user limits** (by the `X-User-Id` header): a token bucket for
   requests per minute and a daily token budget. Either one returns `429`
   with a `Retry-After` header.
4. **PII redaction**: emails and phone numbers become `[EMAIL_1]`,
   `[PHONE_1]` before the text leaves the service. The log records which
   placeholders were used, never the values.
5. **The model call**, with a timeout and retries from the SDK. Provider
   errors become `502` with a friendly message, and the error type is logged.
6. **Usage**: tokens are logged and counted against the user's budget; the
   placeholders in the answer are replaced with the real values.

## Run it

Tests (from the repo root; they need no model):

```bash
uv run pytest day7_production_and_cloud/service
```

Locally, against Ollama running on your machine:

```bash
cd day7_production_and_cloud/service
uv run --project ../.. uvicorn support_service.main:app --reload
curl localhost:8000/ready
curl -X POST localhost:8000/ask -H 'content-type: application/json' \
     -H 'x-user-id: asha' -d '{"question": "Email me at asha@example.com about refunds"}'
```

Watch the terminal: each request prints JSON log lines with the same
`request_id`.

In Docker, with Ollama in a container too:

```bash
cd day7_production_and_cloud/service
docker compose up --build
```

## Things to try

- Send 21 requests in a minute with the same `x-user-id` and look at the
  `429` and its `Retry-After` header.
- Stop Ollama and call `/health` and `/ready`: the service is alive but not
  ready, so a platform would stop sending it traffic without restarting it.
- Point it at a cloud model by setting `SERVICE_BASE_URL`, `SERVICE_API_KEY`
  and `SERVICE_MODEL` (in a git-ignored `.env` file), with no code change.
- Add OpenTelemetry spans (practice p06) around the model call.
- Copy `ci.yml` into a repo's `.github/workflows/` and push.

## What it leaves out (on purpose)

The limits live in memory, so they reset on restart and aren't shared
between replicas; in production they'd live in Redis or an API gateway.
There's no authentication (put the service behind your identity provider or
gateway), no eval gate (add your golden set, section 3 of the README) and
no tracing exporter.
