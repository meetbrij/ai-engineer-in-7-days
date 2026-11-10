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
        self.calls += 1
        self.input_tokens += input_tokens
        self.output_tokens += output_tokens

    @property
    def cost_usd(self) -> float:
        """Total cost so far, rounded to 6 decimals."""
        cost = (
            self.input_tokens * self.price_in_per_m
            + self.output_tokens * self.price_out_per_m
        ) / 1_000_000
        return round(cost, 6)

    def summary(self) -> str:
        """e.g. '3 calls, 1,250 in / 340 out tokens, $0.000520'"""
        return (
            f"{self.calls} calls, {self.input_tokens:,} in / "
            f"{self.output_tokens:,} out tokens, ${self.cost_usd:.6f}"
        )
