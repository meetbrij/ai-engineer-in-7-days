"""Connects to an MCP server and exposes its tools to an LLM."""

import json
from contextlib import AsyncExitStack
from dataclasses import dataclass

from mcp import Client


@dataclass
class ToolCallRecord:
    name: str
    arguments: dict | None  # None when the model sent invalid JSON
    ok: bool


class McpToolbox:
    """An async context manager around an MCP client.

        async with McpToolbox(server) as toolbox:
            toolbox.tools                     # OpenAI tool definitions
            await toolbox.call("revenue_by", '{"dimension": "region"}')

    `server` is anything mcp.Client accepts: an MCPServer object (in-process),
    StdioServerParameters (a subprocess) or a URL (Streamable HTTP).
    """

    def __init__(self, server, max_chars: int = 4000):
        self.server = server
        self.max_chars = max_chars
        self.tools: list[dict] = []
        self.calls: list[ToolCallRecord] = []
        self._stack: AsyncExitStack | None = None
        self._client: Client | None = None

    async def __aenter__(self) -> "McpToolbox":
        """Connect, list the server's tools and convert them to OpenAI tool
        definitions in self.tools:
            {"type": "function", "function": {"name", "description" (or ""),
                                              "parameters": input_schema}}
        """
        self._stack = AsyncExitStack()
        self._client = await self._stack.enter_async_context(Client(self.server))
        listed = await self._client.list_tools()
        self.tools = [
            {
                "type": "function",
                "function": {
                    "name": tool.name,
                    "description": tool.description or "",
                    "parameters": tool.input_schema,
                },
            }
            for tool in listed.tools
        ]
        return self

    async def __aexit__(self, *exc_info) -> None:
        if self._stack is not None:
            await self._stack.aclose()
        self._stack = self._client = None

    async def call(self, name: str, arguments: str) -> str:
        """Run one tool call from the model and return text for the model.

        Never raises for model mistakes:
          - arguments not a JSON object -> "error: arguments are not valid JSON"
            (recorded with arguments None, ok False; the server isn't called)
          - result.is_error              -> "error: " + the result text
        The result text joins the text of all content blocks with "\\n" and is
        cut to max_chars, plus "... [truncated]". Every call is appended to
        self.calls as a ToolCallRecord.
        """
        if self._client is None:
            raise RuntimeError("use McpToolbox inside 'async with'")
        try:
            args = json.loads(arguments)
        except json.JSONDecodeError:
            args = None
        if not isinstance(args, dict):
            self.calls.append(ToolCallRecord(name, None, False))
            return "error: arguments are not valid JSON"
        result = await self._client.call_tool(name, args)
        self.calls.append(ToolCallRecord(name, args, not result.is_error))
        text = "\n".join(
            block.text for block in result.content if hasattr(block, "text")
        )
        if result.is_error:
            text = "error: " + text
        if len(text) > self.max_chars:
            text = text[: self.max_chars] + "... [truncated]"
        return text
