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
    if isinstance(exc, openai.APITimeoutError):
        return LLMError("The model took too long to answer. Please try again.")
    if isinstance(exc, openai.APIConnectionError):
        return LLMError(f"Can't reach the model at {base_url}. Is it running?")
    if isinstance(exc, openai.AuthenticationError):
        return LLMError("The model rejected the API key. Check COPILOT_API_KEY.")
    if isinstance(exc, openai.RateLimitError):
        return LLMError("Too many requests right now. Wait a moment and retry.")
    if isinstance(exc, openai.APIStatusError):
        return LLMError(f"The model API returned an error (HTTP {exc.status_code}).")
    return LLMError("Unexpected model error.")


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
        try:
            stream = self.client.chat.completions.create(
                model=self.settings.model,
                messages=build_chat_messages(history),
                temperature=self.settings.temperature,
                max_tokens=self.settings.max_tokens,
                stream=True,
                stream_options={"include_usage": True},
            )
            for chunk in stream:
                if chunk.usage:
                    self.tracker.add(
                        chunk.usage.prompt_tokens, chunk.usage.completion_tokens
                    )
                if chunk.choices and chunk.choices[0].delta.content:
                    yield chunk.choices[0].delta.content
        except openai.OpenAIError as exc:
            raise friendly_error(exc, self.settings.base_url) from exc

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
        messages = build_triage_messages(ticket)
        schema = {
            "type": "json_schema",
            "json_schema": {
                "name": "TicketTriage",
                "schema": TicketTriage.model_json_schema(),
            },
        }
        for attempt in range(max_repairs + 1):
            try:
                response = self.client.chat.completions.create(
                    model=self.settings.model,
                    messages=messages,
                    temperature=0,
                    max_tokens=self.settings.max_tokens,
                    response_format=schema,
                )
            except openai.OpenAIError as exc:
                raise friendly_error(exc, self.settings.base_url) from exc
            if response.usage:
                self.tracker.add(
                    response.usage.prompt_tokens, response.usage.completion_tokens
                )
            reply = response.choices[0].message.content or ""
            try:
                return TicketTriage.model_validate_json(reply)
            except ValidationError as exc:
                if attempt == max_repairs:
                    raise TriageError(f"invalid triage after repairs: {exc}") from exc
                problems = "\n".join(
                    f"- {'.'.join(map(str, e['loc'])) or 'json'}: {e['msg']}"
                    for e in exc.errors()
                )
                messages = [
                    *messages,
                    {"role": "assistant", "content": reply},
                    {"role": "user", "content": REPAIR_PROMPT.format(errors=problems)},
                ]
        raise AssertionError("unreachable")


def triage_as_json(triage: TicketTriage) -> str:
    """Pretty JSON for display."""
    return json.dumps(triage.model_dump(), indent=2)
