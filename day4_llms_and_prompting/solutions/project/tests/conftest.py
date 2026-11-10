"""A fake OpenAI-compatible server, built with httpx.MockTransport.

No test here calls a real model. A test gives the fake server a *script*:
one entry per expected request, answered in order:

    {"content": "Hi!", "usage": (12, 3)}          a normal completion
    {"stream": ["Hel", "lo"], "usage": (12, 3)}   a streamed completion (SSE)
    500                                           an HTTP error with a JSON body
    httpx.ConnectTimeout("slow")                  a network failure

Note: no `import copilot` here. This file loads before pytest sets up the
import path for the package.
"""

import json

import httpx
import pytest


class FakeOpenAI:
    def __init__(self, script: list):
        self.script = list(script)
        self.requests: list[dict] = []  # parsed JSON bodies, in order

    def __call__(self, request: httpx.Request) -> httpx.Response:
        body = json.loads(request.content)
        self.requests.append(body)
        if not self.script:
            raise AssertionError("fake server got more requests than scripted")
        step = self.script.pop(0)
        if isinstance(step, Exception):
            raise step
        if isinstance(step, int):
            return httpx.Response(
                step, json={"error": {"message": f"fake error {step}", "type": "x"}}
            )
        usage = step.get("usage", (10, 5))
        usage_json = {
            "prompt_tokens": usage[0],
            "completion_tokens": usage[1],
            "total_tokens": sum(usage),
        }
        if "stream" in step:
            return self._sse(body["model"], step["stream"], usage_json)
        return httpx.Response(
            200,
            json={
                "id": "cmpl-1",
                "object": "chat.completion",
                "created": 1,
                "model": body["model"],
                "choices": [
                    {
                        "index": 0,
                        "message": {"role": "assistant", "content": step["content"]},
                        "finish_reason": step.get("finish_reason", "stop"),
                    }
                ],
                "usage": usage_json,
            },
        )

    @staticmethod
    def _sse(model: str, pieces: list[str], usage: dict) -> httpx.Response:
        def chunk(delta: dict, finish=None, with_usage=False) -> dict:
            data = {
                "id": "cmpl-1",
                "object": "chat.completion.chunk",
                "created": 1,
                "model": model,
                "choices": []
                if with_usage
                else [{"index": 0, "delta": delta, "finish_reason": finish}],
            }
            if with_usage:
                data["usage"] = usage
            return data

        events = [chunk({"role": "assistant", "content": ""})]
        events += [chunk({"content": p}) for p in pieces]
        events.append(chunk({}, finish="stop"))
        events.append(chunk({}, with_usage=True))
        body = "".join(f"data: {json.dumps(e)}\n\n" for e in events)
        body += "data: [DONE]\n\n"
        return httpx.Response(
            200, content=body.encode(), headers={"content-type": "text/event-stream"}
        )


@pytest.fixture
def fake_openai():
    """fake_openai(script) -> (server, httpx.Client wired to it)."""

    def factory(script: list) -> tuple[FakeOpenAI, httpx.Client]:
        server = FakeOpenAI(script)
        return server, httpx.Client(transport=httpx.MockTransport(server))

    return factory
