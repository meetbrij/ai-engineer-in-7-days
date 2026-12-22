"""McpToolbox: MCP tools as OpenAI tools, and safe tool execution."""

import asyncio
import json

import pytest
from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

from report_agent.toolbox import McpToolbox, ToolCallRecord


def tiny_server() -> MCPServer:
    server = MCPServer("tiny")

    @server.tool()
    def echo(text: str) -> str:
        """Repeat the text."""
        return text

    @server.tool()
    def fail(reason: str) -> str:
        """Always fails."""
        raise ToolError(f"failed: {reason}")

    @server.tool()
    def nodoc() -> str:
        return "x"

    return server


def run(fn, **kwargs):
    async def main():
        async with McpToolbox(tiny_server(), **kwargs) as toolbox:
            return await fn(toolbox)

    return asyncio.run(main())


def test_tools_in_openai_format():
    async def check(toolbox):
        return toolbox.tools

    tools = {t["function"]["name"]: t for t in run(check)}
    assert set(tools) == {"echo", "fail", "nodoc"}
    assert tools["echo"]["type"] == "function"
    assert tools["echo"]["function"]["description"] == "Repeat the text."
    assert tools["echo"]["function"]["parameters"]["required"] == ["text"]
    assert tools["nodoc"]["function"]["description"] == ""


def test_call_and_record():
    async def check(toolbox):
        ok = await toolbox.call("echo", '{"text": "hi"}')
        bad = await toolbox.call("fail", '{"reason": "disk full"}')
        return ok, bad, toolbox.calls

    ok, bad, calls = run(check)
    assert ok == "hi"
    assert bad.startswith("error: ")
    assert "failed: disk full" in bad
    assert calls == [
        ToolCallRecord("echo", {"text": "hi"}, True),
        ToolCallRecord("fail", {"reason": "disk full"}, False),
    ]


@pytest.mark.parametrize("raw", ["{oops", "[]", '"text"'])
def test_invalid_arguments(raw):
    async def check(toolbox):
        return await toolbox.call("echo", raw), toolbox.calls

    text, calls = run(check)
    assert text == "error: arguments are not valid JSON"
    assert calls == [ToolCallRecord("echo", None, False)]


def test_truncation():
    async def check(toolbox):
        return await toolbox.call("echo", json.dumps({"text": "y" * 50}))

    assert run(check, max_chars=5) == "yyyyy... [truncated]"


def test_call_outside_context_manager():
    toolbox = McpToolbox(tiny_server())
    with pytest.raises(RuntimeError, match="async with"):
        asyncio.run(toolbox.call("echo", "{}"))
