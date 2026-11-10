"""Token and cost tracking across calls."""

from dataclasses import dataclass


@dataclass
class UsageTracker:
    """Running totals for every LLM call made in a session."""

    price_in_per_m: float = 0.0
    price_out_per_m: float = 0.0
    calls: int = 0
    input_tokens: int = 0
    output_tokens: int = 0

    def add(self, input_tokens: int, output_tokens: int) -> None:
        """Record one call."""
        raise NotImplementedError

    @property
    def cost_usd(self) -> float:
        """Total cost so far, rounded to 6 decimals."""
        raise NotImplementedError

    def summary(self) -> str:
        """e.g. '3 calls, 1,250 in / 340 out tokens, $0.000520'"""
        raise NotImplementedError
