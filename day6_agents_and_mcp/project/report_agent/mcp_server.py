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
    raise NotImplementedError


if __name__ == "__main__":
    build_server(analytics.load_sales(get_settings().data_path)).run()
