"""The MCP server, tested in-process with mcp.Client (no subprocess)."""

import asyncio
import json
from pathlib import Path

from mcp import Client

from report_agent.analytics import load_sales
from report_agent.mcp_server import build_server

DATA = Path(__file__).resolve().parent.parent / "data" / "sales.csv"


def with_client(fn):
    async def main():
        async with Client(build_server(load_sales(DATA))) as client:
            return await fn(client)

    return asyncio.run(main())


def test_server_and_tools():
    async def check(client):
        return client.server_info.name, (await client.list_tools()).tools

    name, tools = with_client(check)
    assert name == "sales-analytics"
    by_name = {t.name: t for t in tools}
    assert set(by_name) == {"revenue_by", "monthly_revenue", "top_products"}
    dimension = by_name["revenue_by"].input_schema["properties"]["dimension"]
    assert dimension["enum"] == ["region", "category", "channel", "product"]
    assert by_name["revenue_by"].input_schema["required"] == ["dimension"]
    n = by_name["top_products"].input_schema["properties"]["n"]
    assert (n["minimum"], n["maximum"], n["default"]) == (1, 20, 5)
    assert all(t.description for t in tools)


def test_revenue_by():
    async def check(client):
        return await client.call_tool(
            "revenue_by", {"dimension": "category", "month": "2026-11"}
        )

    result = with_client(check)
    assert result.is_error is False
    data = json.loads(result.content[0].text)
    assert data["dimension"] == "category"
    assert data["month"] == "2026-11"
    assert data["rows"][0]["category"] == "Electronics"
    assert data["rows"][0]["revenue"] == 3953.0


def test_monthly_and_top():
    async def check(client):
        monthly = await client.call_tool("monthly_revenue", {"region": "South"})
        top = await client.call_tool("top_products", {"n": 1})
        return json.loads(monthly.content[0].text), json.loads(top.content[0].text)

    monthly, top = with_client(check)
    assert monthly["region"] == "South"
    assert len(monthly["rows"]) == 6
    assert top["rows"][0]["rank"] == 1
    assert len(top["rows"]) == 1


def test_errors_reach_the_model():
    async def check(client):
        return [
            await client.call_tool(
                "revenue_by", {"dimension": "region", "month": "Nov"}
            ),
            await client.call_tool("monthly_revenue", {"region": "Mars"}),
            await client.call_tool("top_products", {"n": 50}),
            await client.call_tool("revenue_by", {"dimension": "colour"}),
        ]

    results = with_client(check)
    assert all(r.is_error for r in results)
    texts = [r.content[0].text for r in results]
    assert "use YYYY-MM" in texts[0]
    assert "unknown region 'Mars'" in texts[1]
    assert "less than or equal to 20" in texts[2]
    assert "Input should be 'region'" in texts[3]


def test_summary_resource():
    async def check(client):
        return await client.read_resource("sales://summary")

    data = json.loads(with_client(check).contents[0].text)
    assert data["orders"] == 371
    assert data["date_to"] == "2026-12-31"
