"""P09 - An MCP Inventory Server  [Medium]  - SOLUTION

Original problem (not from LeetCode).

Build an MCP server with two tools and a resource, using the MCP Python
SDK (v2: MCPServer, the successor of FastMCP).

    server = build_server({"SKU-1": {"name": "Desk lamp", "stock": 4}, ...})

The inventory dict is the server's data: tools read and change it.

Tool check_stock(sku: str) -> int
  - Docstring (the model reads it): "Units in stock for a product SKU,
    e.g. SKU-1."
  - Unknown SKU: raise ToolError(f"unknown SKU {sku}").

Tool reserve(sku: str, quantity: int) -> dict
  - Docstring: "Reserve units of a SKU for an order."
  - quantity must be between 1 and 10: declare it as
    Annotated[int, Field(ge=1, le=10)] so the schema itself carries the
    limits (and the SDK rejects bad values before your code runs).
  - Unknown SKU: ToolError(f"unknown SKU {sku}").
  - Not enough stock: ToolError(f"only {stock} left of {sku}").
  - Otherwise subtract the quantity from the stock and return
    {"sku": sku, "reserved": quantity, "remaining": <new stock>}.

Resource "inventory://skus" (name it list_skus)
  - Returns json.dumps of the sorted list of SKUs.

Name the server "inventory". Use ToolError (from
mcp.server.mcpserver.exceptions) for expected failures so the model sees
your message; any other exception would reach the client only as a
generic "Error executing tool ...".

Concepts: MCP tools and resources, Annotated + Field, in-process testing.

Run the tests:
    uv run pytest day6_agents_and_mcp/solutions/p09_mcp_server.py
"""

import asyncio
import json
from typing import Annotated

from mcp import Client
from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from pydantic import Field


def build_server(inventory: dict[str, dict]) -> MCPServer:
    server = MCPServer("inventory")

    def item(sku: str) -> dict:
        if sku not in inventory:
            raise ToolError(f"unknown SKU {sku}")
        return inventory[sku]

    @server.tool()
    def check_stock(sku: str) -> int:
        """Units in stock for a product SKU, e.g. SKU-1."""
        return item(sku)["stock"]

    @server.tool()
    def reserve(sku: str, quantity: Annotated[int, Field(ge=1, le=10)]) -> dict:
        """Reserve units of a SKU for an order."""
        product = item(sku)
        if product["stock"] < quantity:
            raise ToolError(f"only {product['stock']} left of {sku}")
        product["stock"] -= quantity
        return {"sku": sku, "reserved": quantity, "remaining": product["stock"]}

    @server.resource("inventory://skus")
    def list_skus() -> str:
        """All SKUs in the inventory."""
        return json.dumps(sorted(inventory))

    return server


# --- Tests: don't edit below this line ---------------------------------------


def inventory():
    return {
        "SKU-2": {"name": "Office chair", "stock": 0},
        "SKU-1": {"name": "Desk lamp", "stock": 4},
    }


def run(coro_fn, data=None):
    """Connect a client to a fresh server and run coro_fn(client, data)."""
    data = data if data is not None else inventory()

    async def main():
        async with Client(build_server(data)) as client:
            return await coro_fn(client, data)

    return asyncio.run(main())


def test_server_name_and_tools():
    async def check(client, data):
        listed = await client.list_tools()
        return client.server_info.name, {t.name: t for t in listed.tools}

    name, tools = run(check)
    assert name == "inventory"
    assert set(tools) == {"check_stock", "reserve"}
    assert (
        tools["check_stock"].description
        == "Units in stock for a product SKU, e.g. SKU-1."
    )
    schema = tools["reserve"].input_schema
    assert schema["required"] == ["sku", "quantity"]
    assert schema["properties"]["quantity"]["minimum"] == 1
    assert schema["properties"]["quantity"]["maximum"] == 10


def test_check_stock():
    async def check(client, data):
        ok = await client.call_tool("check_stock", {"sku": "SKU-1"})
        bad = await client.call_tool("check_stock", {"sku": "SKU-9"})
        return ok, bad

    ok, bad = run(check)
    assert (ok.is_error, ok.content[0].text) == (False, "4")
    assert bad.is_error is True
    assert "unknown SKU SKU-9" in bad.content[0].text


def test_reserve_changes_stock():
    async def check(client, data):
        result = await client.call_tool("reserve", {"sku": "SKU-1", "quantity": 3})
        return result, data

    result, data = run(check)
    assert result.is_error is False
    assert json.loads(result.content[0].text) == {
        "sku": "SKU-1",
        "reserved": 3,
        "remaining": 1,
    }
    assert data["SKU-1"]["stock"] == 1


def test_reserve_errors():
    async def check(client, data):
        texts = []
        for args in (
            {"sku": "SKU-2", "quantity": 1},
            {"sku": "SKU-9", "quantity": 1},
            {"sku": "SKU-1", "quantity": 11},
            {"sku": "SKU-1", "quantity": 0},
        ):
            result = await client.call_tool("reserve", args)
            assert result.is_error is True
            texts.append(result.content[0].text)
        return texts, data

    texts, data = run(check)
    assert "only 0 left of SKU-2" in texts[0]
    assert "unknown SKU SKU-9" in texts[1]
    assert "less than or equal to 10" in texts[2]
    assert "greater than or equal to 1" in texts[3]
    assert data["SKU-1"]["stock"] == 4  # nothing reserved


def test_resource():
    async def check(client, data):
        resource = await client.read_resource("inventory://skus")
        return resource.contents[0].text

    assert json.loads(run(check)) == ["SKU-1", "SKU-2"]
