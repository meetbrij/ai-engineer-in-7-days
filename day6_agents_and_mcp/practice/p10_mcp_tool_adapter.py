"""P10 - MCP Tools for Your Own Agent  [Medium]

Original problem (not from LeetCode).

Connect your own agent to an MCP server: convert its tools to OpenAI tool
definitions, and execute the model's tool calls through the MCP client with
an allow-list and a size limit.

to_openai_tools(tools) -> list[dict]
  - tools: the list from (await client.list_tools()).tools.
  - Each becomes {"type": "function", "function": {"name": t.name,
    "description": t.description or "", "parameters": t.input_schema}}.

McpExecutor(client, allowed=None, max_chars=2000)
  - client: a connected mcp.Client. allowed: a set of tool names the agent
    may call (None means all).

  async tools() -> list[dict]
      The server's tools as OpenAI definitions, keeping only allowed ones.

  async call(name, arguments) -> str        (never raises)
      arguments is the JSON string from the model.
      - name not allowed       -> "error: tool not allowed: <name>"
      - not valid JSON, or not an object
                               -> "error: arguments are not valid JSON"
      - otherwise call the tool. Join the text of every content block that
        has a `text` attribute with "\n". If result.is_error, return
        "error: " + that text.
      - If the text is longer than max_chars, keep the first max_chars
        characters and add "... [truncated]".
      - self.calls counts how many tools were actually called.

Concepts: adapters, async context managers, defensive parsing.

Run the tests:
    uv run pytest day6_agents_and_mcp/practice/p10_mcp_tool_adapter.py
"""

import asyncio
import json

from mcp import Client
from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError


def to_openai_tools(tools) -> list[dict]:
    raise NotImplementedError


class McpExecutor:
    def __init__(
        self, client: Client, allowed: set[str] | None = None, max_chars: int = 2000
    ):
        raise NotImplementedError

    async def tools(self) -> list[dict]:
        raise NotImplementedError

    async def call(self, name: str, arguments: str) -> str:
        raise NotImplementedError


# --- Tests: don't edit below this line ---------------------------------------


def make_server() -> MCPServer:
    server = MCPServer("crm")

    @server.tool()
    def find_customer(email: str) -> dict:
        """Find a customer by email."""
        if "@" not in email:
            raise ToolError("not an email address")
        return {"email": email, "plan": "pro"}

    @server.tool()
    def export_all() -> str:
        """Export every customer record."""
        return "x" * 50

    @server.tool()
    def delete_customer(email: str) -> str:
        """Delete a customer."""
        return "deleted"

    return server


def run(fn):
    async def main():
        async with Client(make_server()) as client:
            return await fn(client)

    return asyncio.run(main())


def test_to_openai_tools():
    async def check(client):
        return to_openai_tools((await client.list_tools()).tools)

    tools = {t["function"]["name"]: t for t in run(check)}
    assert set(tools) == {"find_customer", "export_all", "delete_customer"}
    find = tools["find_customer"]
    assert find["type"] == "function"
    assert find["function"]["description"] == "Find a customer by email."
    assert find["function"]["parameters"]["required"] == ["email"]


def test_allow_list_filters_tools_and_calls():
    async def check(client):
        executor = McpExecutor(client, allowed={"find_customer", "export_all"})
        names = sorted(t["function"]["name"] for t in await executor.tools())
        denied = await executor.call("delete_customer", '{"email": "a@b.c"}')
        return names, denied, executor.calls

    names, denied, calls = run(check)
    assert names == ["export_all", "find_customer"]
    assert denied == "error: tool not allowed: delete_customer"
    assert calls == 0


def test_call_success_and_error():
    async def check(client):
        executor = McpExecutor(client)
        ok = await executor.call("find_customer", '{"email": "a@b.c"}')
        bad = await executor.call("find_customer", '{"email": "nope"}')
        return ok, bad, executor.calls

    ok, bad, calls = run(check)
    assert json.loads(ok) == {"email": "a@b.c", "plan": "pro"}
    assert bad.startswith("error: ")
    assert "not an email address" in bad
    assert calls == 2


def test_bad_arguments_do_not_reach_the_server():
    async def check(client):
        executor = McpExecutor(client)
        results = [
            await executor.call("find_customer", raw) for raw in ("{oops", "[1]")
        ]
        return results, executor.calls

    results, calls = run(check)
    assert results == ["error: arguments are not valid JSON"] * 2
    assert calls == 0


def test_truncation():
    async def check(client):
        return await McpExecutor(client, max_chars=10).call("export_all", "{}")

    assert run(check) == "xxxxxxxxxx... [truncated]"
