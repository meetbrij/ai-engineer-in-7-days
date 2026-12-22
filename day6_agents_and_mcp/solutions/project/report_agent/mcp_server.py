"""The sales analytics MCP server.

Exposes the functions in analytics.py as MCP tools, plus a resource that
describes the dataset. Run it on its own (stdio) to use it from Claude
Desktop or the MCP Inspector:

    uv run python -m report_agent.mcp_server
"""

import json
from typing import Annotated, Literal

import pandas as pd
from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from pydantic import Field

from report_agent import analytics
from report_agent.config import get_settings

Month = Annotated[
    str | None,
    Field(description="A month as YYYY-MM, e.g. 2026-11. Omit for all months."),
]
Region = Annotated[
    str | None, Field(description="A region: East, North, South or West. Omit for all.")
]
INSTRUCTIONS = (
    "Sales data for an online store, July to December 2026. All revenue figures "
    "are in USD. Read sales://summary first to see what the data covers."
)


def build_server(df: pd.DataFrame) -> MCPServer:
    """An MCP server named "sales-analytics" over the given sales data.

    Tools (docstrings become their descriptions):
      - revenue_by(dimension, month=None) -> {"dimension", "month", "rows"}
      - monthly_revenue(region=None) -> {"region", "rows"}
      - top_products(n=5, month=None, region=None) -> {"rows"}
    Resource: sales://summary, the JSON from analytics.dataset_summary.

    dimension is a Literal of analytics.DIMENSIONS; n is an int from 1 to 20
    (Annotated + Field, so the limits are in the schema). An AnalyticsError
    becomes a ToolError with the same message, so the model sees what's valid.
    """
    server = MCPServer("sales-analytics", instructions=INSTRUCTIONS)

    def run(fn, *args, **kwargs):
        try:
            return fn(df, *args, **kwargs)
        except analytics.AnalyticsError as exc:
            raise ToolError(str(exc)) from exc

    @server.tool()
    def revenue_by(
        dimension: Literal["region", "category", "channel", "product"],
        month: Month = None,
    ) -> dict:
        """Revenue, units, orders and % share per region, category, channel or
        product, highest revenue first. Optionally for one month."""
        rows = run(analytics.revenue_by, dimension, month=month)
        return {"dimension": dimension, "month": month, "rows": rows}

    @server.tool()
    def monthly_revenue(region: Region = None) -> dict:
        """Revenue and orders per month, oldest first, with the % change from
        the previous month. Optionally for one region."""
        return {"region": region, "rows": run(analytics.monthly_revenue, region=region)}

    @server.tool()
    def top_products(
        n: Annotated[int, Field(ge=1, le=20)] = 5,
        month: Month = None,
        region: Region = None,
    ) -> dict:
        """The n best-selling products by revenue, optionally for one month
        and/or region."""
        return {"rows": run(analytics.top_products, n, month=month, region=region)}

    @server.resource("sales://summary")
    def summary() -> str:
        """What the sales data covers: dates, months, regions, categories, totals."""
        return json.dumps(analytics.dataset_summary(df))

    return server


if __name__ == "__main__":
    build_server(analytics.load_sales(get_settings().data_path)).run()
