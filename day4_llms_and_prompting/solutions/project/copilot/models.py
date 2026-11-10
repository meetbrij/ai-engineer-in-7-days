"""The structured output we ask the model for when triaging a ticket."""

from typing import Literal

from pydantic import BaseModel, Field


class TicketTriage(BaseModel):
    """How to route one customer support ticket."""

    category: Literal["billing", "bug", "account", "shipping", "other"]
    priority: int = Field(ge=1, le=5, description="1 = most urgent, 5 = least urgent")
    sentiment: Literal["positive", "neutral", "negative"]
    summary: str = Field(min_length=1, max_length=160, description="one sentence")
    entities: list[str] = Field(
        default_factory=list, description="order ids, product names, amounts"
    )
    needs_human: bool = Field(description="true if an agent must reply personally")
