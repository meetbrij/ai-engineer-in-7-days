"""P05 - JSON Logs with Request IDs and Redaction  [Medium]  - SOLUTION

Original problem (not from LeetCode).

Production logs are JSON, one object per line, tied together by a request
id, and never contain secrets.

request_id: a ContextVar[str | None] (default None). Set it at the start of
each request; every log line then carries it automatically.

JsonFormatter(include_time=True, redact_keys=REDACT_KEYS)
  format(record) returns json.dumps of a dict with keys in this order:
    "ts"          only if include_time: the record's time in UTC,
                  datetime.fromtimestamp(record.created, UTC)
                  .isoformat(timespec="milliseconds")
    "level"       record.levelname
    "logger"      record.name
    "message"     record.getMessage()
    "request_id"  only if request_id is set
    then every EXTRA field passed with logger.info(..., extra={...}): the
    record attributes that a plain LogRecord doesn't have (compute the
    standard names once from logging.LogRecord(...).__dict__, plus
    "message" and "asctime").
    "exception"   only if the record has exc_info: self.formatException(...)
  Redaction: an extra field whose name, lower-cased, EQUALS one of the
  redact_keys or ENDS WITH "_" + one of them ("openai_api_key",
  "refresh_token") gets the value "[REDACTED]". Apply it inside nested
  dicts too. (Plain substring matching would also hide "tokens_out".)
  Values that aren't JSON-serialisable are converted with str().

get_logger(name, stream, level=logging.INFO, include_time=True) -> Logger
  A logger writing JSON to `stream`. Calling it again with the same name
  must not add a second handler (no duplicate lines). Set
  logger.propagate = False so lines aren't also printed by the root logger.

Concepts: logging.Formatter, contextvars, defensive serialisation.

Run the tests:
    uv run pytest day7_production_and_cloud/solutions/p05_json_logging.py
"""

import io
import json
import logging
from contextvars import ContextVar
from datetime import UTC, datetime

import pytest

REDACT_KEYS = ("password", "secret", "token", "api_key", "authorization")
request_id: ContextVar[str | None] = ContextVar("request_id", default=None)

STANDARD_ATTRS = set(
    logging.LogRecord("x", logging.INFO, __file__, 1, "msg", None, None).__dict__
) | {"message", "asctime"}


class JsonFormatter(logging.Formatter):
    def __init__(
        self, include_time: bool = True, redact_keys: tuple[str, ...] = REDACT_KEYS
    ):
        super().__init__()
        self.include_time = include_time
        self.redact_keys = tuple(k.lower() for k in redact_keys)

    def _redact(self, value, key: str = ""):
        name = key.lower()
        if any(name == k or name.endswith("_" + k) for k in self.redact_keys):
            return "[REDACTED]"
        if isinstance(value, dict):
            return {k: self._redact(v, str(k)) for k, v in value.items()}
        return value

    def format(self, record: logging.LogRecord) -> str:
        entry: dict = {}
        if self.include_time:
            entry["ts"] = datetime.fromtimestamp(record.created, UTC).isoformat(
                timespec="milliseconds"
            )
        entry["level"] = record.levelname
        entry["logger"] = record.name
        entry["message"] = record.getMessage()
        rid = request_id.get()
        if rid is not None:
            entry["request_id"] = rid
        for key, value in record.__dict__.items():
            if key not in STANDARD_ATTRS:
                entry[key] = self._redact(value, key)
        if record.exc_info:
            entry["exception"] = self.formatException(record.exc_info)
        return json.dumps(entry, default=str)


def get_logger(
    name: str, stream, level: int = logging.INFO, include_time: bool = True
) -> logging.Logger:
    logger = logging.getLogger(name)
    logger.setLevel(level)
    logger.propagate = False
    if not logger.handlers:
        handler = logging.StreamHandler(stream)
        handler.setFormatter(JsonFormatter(include_time=include_time))
        logger.addHandler(handler)
    return logger


# --- Tests: don't edit below this line ---------------------------------------


@pytest.fixture
def capture(request):
    stream = io.StringIO()
    name = f"test.{request.node.name}"
    logger = get_logger(name, stream, include_time=False)
    yield logger, stream
    logger.handlers.clear()


def lines(stream):
    return [json.loads(line) for line in stream.getvalue().splitlines()]


def test_basic_line(capture):
    logger, stream = capture
    logger.info("hello %s", "world")
    [entry] = lines(stream)
    assert entry == {"level": "INFO", "logger": logger.name, "message": "hello world"}
    assert list(entry) == ["level", "logger", "message"]


def test_request_id_and_extras(capture):
    logger, stream = capture
    token = request_id.set("r-42")
    try:
        logger.warning("llm call", extra={"model": "m", "tokens_out": 96})
    finally:
        request_id.reset(token)
    logger.info("after")
    first, second = lines(stream)
    assert first == {
        "level": "WARNING",
        "logger": logger.name,
        "message": "llm call",
        "request_id": "r-42",
        "model": "m",
        "tokens_out": 96,
    }
    assert "request_id" not in second


def test_redaction(capture):
    logger, stream = capture
    logger.info(
        "config",
        extra={
            "OPENAI_API_KEY": "sk-123",
            "db": {
                "user": "app",
                "password": "hunter2",
                "auth": {"refresh_token": "t"},
            },
            "model": "m",
        },
    )
    [entry] = lines(stream)
    assert entry["OPENAI_API_KEY"] == "[REDACTED]"
    assert entry["db"] == {
        "user": "app",
        "password": "[REDACTED]",
        "auth": {"refresh_token": "[REDACTED]"},
    }
    assert entry["model"] == "m"


def test_exception_and_unserialisable(capture):
    logger, stream = capture
    try:
        raise KeyError("ORD-9")
    except KeyError:
        logger.exception(
            "lookup failed", extra={"when": datetime(2026, 1, 2, tzinfo=UTC)}
        )
    [entry] = lines(stream)
    assert entry["level"] == "ERROR"
    assert "KeyError: 'ORD-9'" in entry["exception"]
    assert entry["when"] == "2026-01-02 00:00:00+00:00"


def test_timestamp():
    stream = io.StringIO()
    logger = get_logger("test.time", stream)
    try:
        logger.info("x")
        ts = json.loads(stream.getvalue())["ts"]
        assert ts.endswith("+00:00")
        assert len(ts) == len("2026-01-02T03:04:05.678+00:00")
        assert list(json.loads(stream.getvalue()))[0] == "ts"
    finally:
        logger.handlers.clear()


def test_no_duplicate_handlers(capture):
    logger, stream = capture
    again = get_logger(logger.name, stream, include_time=False)
    assert again is logger
    logger.info("once")
    assert len(lines(stream)) == 1
    assert logger.propagate is False
