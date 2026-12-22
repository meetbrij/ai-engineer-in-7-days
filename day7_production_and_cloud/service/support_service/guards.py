"""Input guards: PII redaction and per-user limits (see practice p08, p09)."""

import re
import time
from collections import defaultdict
from datetime import UTC, datetime

PII_PATTERNS = {
    "EMAIL": re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"),
    "PHONE": re.compile(r"\+?\(?\d[\d ()-]{7,}\d"),
}


def redact(text: str) -> tuple[str, dict[str, str]]:
    """Replace emails and phone numbers with placeholders; return the mapping."""
    mapping: dict[str, str] = {}
    for label, pattern in PII_PATTERNS.items():
        seen: dict[str, str] = {}

        def replace(match: re.Match, label=label, seen=seen) -> str:
            value = match.group(0)
            if label == "PHONE" and not 10 <= sum(c.isdigit() for c in value) <= 15:
                return value
            if value not in seen:
                seen[value] = f"[{label}_{len(seen) + 1}]"
                mapping[seen[value]] = value
            return seen[value]

        text = pattern.sub(replace, text)
    return text, mapping


def restore(text: str, mapping: dict[str, str]) -> str:
    for placeholder, value in mapping.items():
        text = text.replace(placeholder, value)
    return text


class UserLimits:
    """A token bucket per user (requests per minute) plus a daily token budget."""

    def __init__(
        self, requests_per_minute: int, daily_token_budget: int, clock=time.time
    ):
        self.rpm = requests_per_minute
        self.budget = daily_token_budget
        self.clock = clock
        self.buckets: dict[str, tuple[float, float]] = {}  # user -> (tokens, last)
        self.usage: dict[tuple[str, str], int] = defaultdict(int)

    def _today(self) -> str:
        return datetime.fromtimestamp(self.clock(), UTC).date().isoformat()

    def check(self, user: str) -> tuple[bool, str, float]:
        """(allowed, reason, retry_after_seconds)."""
        if self.usage[(user, self._today())] >= self.budget:
            return False, "daily token budget used up", 3600.0
        now = self.clock()
        tokens, last = self.buckets.get(user, (float(self.rpm), now))
        tokens = min(self.rpm, tokens + (now - last) * self.rpm / 60)
        if tokens < 1:
            self.buckets[user] = (tokens, now)
            return False, "too many requests", round((1 - tokens) * 60 / self.rpm, 2)
        self.buckets[user] = (tokens - 1, now)
        return True, "ok", 0.0

    def record(self, user: str, tokens: int) -> None:
        self.usage[(user, self._today())] += tokens
