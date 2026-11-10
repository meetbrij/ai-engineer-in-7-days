"""All model calls go through the LLM class.

The rest of the app never touches the OpenAI SDK directly, so switching
providers, adding retries or tracking cost happens in one place.
"""

import json
from collections.abc import Iterator

import httpx
import openai
from pydantic import ValidationError

from copilot.config import Settings
from copilot.models import TicketTriage
from copilot.prompts import REPAIR_PROMPT, build_chat_messages, build_triage_messages
from copilot.usage import UsageTracker


class LLMError(Exception):
    """A model call failed. str(error) is a message safe to show users."""


class TriageError(Exception):
    """The model kept returning output that doesn't match TicketTriage."""


def friendly_error(exc: openai.OpenAIError, base_url: str) -> LLMError:
    """Map SDK exceptions to messages a user can act on.

    APITimeoutError     -> "The model took too long to answer. Please try again."
    APIConnectionError  -> "Can't reach the model at <base_url>. Is it running?"
    AuthenticationError -> "The model rejected the API key. Check COPILOT_API_KEY."
    RateLimitError      -> "Too many requests right now. Wait a moment and retry."
    APIStatusError      -> "The model API returned an error (HTTP <status>)."
    anything else       -> "Unexpected model error."
    Order matters: APITimeoutError is a subclass of APIConnectionError, and
    AuthenticationError / RateLimitError are subclasses of APIStatusError.
    """
    raise NotImplementedError


class LLM:
    def __init__(
        self,
        settings: Settings,
        http_client: httpx.Client | None = None,
        tracker: UsageTracker | None = None,
    ):
        """`http_client` lets tests plug in a fake server (httpx.MockTransport)."""
        self.settings = settings
        self.tracker = tracker or UsageTracker(
            settings.price_in_per_m, settings.price_out_per_m
        )
        self.client = openai.OpenAI(
            base_url=settings.base_url,
            api_key=settings.api_key.get_secret_value(),
            timeout=settings.timeout_s,
            max_retries=settings.max_retries,  # the SDK retries 429/5xx/timeouts
            http_client=http_client,
        )

    def stream_reply(self, history: list[dict]) -> Iterator[str]:
        """Stream the assistant's reply to a chat history, piece by piece.

        - messages = build_chat_messages(history)
        - stream=True with stream_options={"include_usage": True}, plus the
          model, temperature and max_tokens from settings
        - yield each non-empty delta.content
        - the final chunk carries `usage` (and no choices): record it in
          self.tracker
        - SDK errors become LLMError via friendly_error(...), raised `from` exc
        """
        raise NotImplementedError

    def triage(self, ticket: str, max_repairs: int = 1) -> TicketTriage:
        """Classify a ticket into a validated TicketTriage.

        - messages = build_triage_messages(ticket)
        - temperature 0 and response_format = a JSON schema built from
          TicketTriage.model_json_schema()
        - record usage for every call
        - validate the reply with TicketTriage.model_validate_json
        - if invalid: append the bad reply (assistant) and REPAIR_PROMPT with
          the errors (user), then try again, up to `max_repairs` times
        - still invalid -> TriageError; SDK errors -> LLMError (from exc)
        """
        raise NotImplementedError


def triage_as_json(triage: TicketTriage) -> str:
    """Pretty JSON for display."""
    return json.dumps(triage.model_dump(), indent=2)
