"""P06 - Run Tool Calls in Parallel  [Medium]  - SOLUTION

Original problem (not from LeetCode).

Models often request several tool calls in one turn ("look up these three
orders"). Run them concurrently, but safely: a limit on concurrency, a
timeout per call, and failures turned into results instead of exceptions.

    results = await run_tool_calls(calls, tools, timeout=5.0, max_concurrency=4)

  - calls: list of ToolCall(id, name, arguments) where arguments is a dict.
  - tools: dict of name -> async function, called as await fn(**arguments).
  - Return one ToolResult(id, ok, content) per call, in the SAME order as
    calls, whatever order they finish in.
  - content for a successful call is str(return value).
  - unknown tool name      -> ok False, content "unknown tool: <name>"
  - slower than timeout    -> ok False, content "timed out after <timeout>s"
  - the tool raises        -> ok False, content "<ExceptionType>: <message>"
  - At most max_concurrency calls run at the same time (asyncio.Semaphore).
    The timeout covers only the tool's own run, not time spent waiting for
    the semaphore.
  - One failure never stops the others. Raise ValueError if
    max_concurrency < 1.

Concepts: asyncio.gather, asyncio.timeout (or wait_for), Semaphore.

Run the tests:
    uv run pytest day6_agents_and_mcp/solutions/p06_parallel_tools.py
"""

import asyncio
import time
from collections.abc import Awaitable, Callable
from dataclasses import dataclass

import pytest


@dataclass
class ToolCall:
    id: str
    name: str
    arguments: dict


@dataclass
class ToolResult:
    id: str
    ok: bool
    content: str


async def run_tool_calls(
    calls: list[ToolCall],
    tools: dict[str, Callable[..., Awaitable]],
    timeout: float = 5.0,
    max_concurrency: int = 4,
) -> list[ToolResult]:
    if max_concurrency < 1:
        raise ValueError("max_concurrency must be at least 1")
    semaphore = asyncio.Semaphore(max_concurrency)

    async def run_one(call: ToolCall) -> ToolResult:
        fn = tools.get(call.name)
        if fn is None:
            return ToolResult(call.id, False, f"unknown tool: {call.name}")
        async with semaphore:  # wait for a slot first ...
            try:
                async with asyncio.timeout(timeout):  # ... then time only the run
                    value = await fn(**call.arguments)
            except TimeoutError:
                return ToolResult(call.id, False, f"timed out after {timeout}s")
            except Exception as exc:
                return ToolResult(call.id, False, f"{type(exc).__name__}: {exc}")
        return ToolResult(call.id, True, str(value))

    # gather keeps the order of its arguments, whatever order they finish in
    return list(await asyncio.gather(*(run_one(call) for call in calls)))


# --- Tests: don't edit below this line ---------------------------------------


class Tracker:
    """Async tools that record how many run at the same time."""

    def __init__(self):
        self.running = 0
        self.peak = 0

    def tool(self, delay: float, result=None, error: Exception | None = None):
        async def fn(**kwargs):
            self.running += 1
            self.peak = max(self.peak, self.running)
            try:
                await asyncio.sleep(delay)
                if error:
                    raise error
                return result if result is not None else kwargs
            finally:
                self.running -= 1

        return fn


def test_results_in_call_order():
    t = Tracker()
    tools = {"slow": t.tool(0.05, "slow done"), "fast": t.tool(0.0, "fast done")}
    calls = [ToolCall("1", "slow", {}), ToolCall("2", "fast", {})]
    results = asyncio.run(run_tool_calls(calls, tools))
    assert results == [
        ToolResult("1", True, "slow done"),
        ToolResult("2", True, "fast done"),
    ]


def test_arguments_and_str_conversion():
    t = Tracker()
    results = asyncio.run(
        run_tool_calls([ToolCall("a", "echo", {"x": 1})], {"echo": t.tool(0)})
    )
    assert results == [ToolResult("a", True, "{'x': 1}")]


def test_runs_concurrently():
    t = Tracker()
    tools = {"wait": t.tool(0.1, "ok")}
    calls = [ToolCall(str(i), "wait", {}) for i in range(4)]
    start = time.perf_counter()
    asyncio.run(run_tool_calls(calls, tools, max_concurrency=4))
    assert time.perf_counter() - start < 0.3
    assert t.peak == 4


def test_concurrency_limit():
    t = Tracker()
    calls = [ToolCall(str(i), "wait", {}) for i in range(5)]
    asyncio.run(run_tool_calls(calls, {"wait": t.tool(0.02, "ok")}, max_concurrency=2))
    assert t.peak == 2


def test_failures_become_results():
    t = Tracker()
    tools = {
        "boom": t.tool(0, error=KeyError("ORD-9")),
        "slow": t.tool(0.5, "late"),
        "ok": t.tool(0, "fine"),
    }
    calls = [
        ToolCall("1", "boom", {}),
        ToolCall("2", "slow", {}),
        ToolCall("3", "nope", {}),
        ToolCall("4", "ok", {}),
    ]
    results = asyncio.run(run_tool_calls(calls, tools, timeout=0.05))
    assert results == [
        ToolResult("1", False, "KeyError: 'ORD-9'"),
        ToolResult("2", False, "timed out after 0.05s"),
        ToolResult("3", False, "unknown tool: nope"),
        ToolResult("4", True, "fine"),
    ]


def test_timeout_excludes_waiting_for_a_slot():
    t = Tracker()
    calls = [ToolCall(str(i), "wait", {}) for i in range(3)]
    results = asyncio.run(
        run_tool_calls(
            calls, {"wait": t.tool(0.05, "ok")}, timeout=0.08, max_concurrency=1
        )
    )
    assert all(r.ok for r in results)


def test_empty_and_invalid():
    assert asyncio.run(run_tool_calls([], {})) == []
    with pytest.raises(ValueError):
        asyncio.run(run_tool_calls([], {}, max_concurrency=0))
