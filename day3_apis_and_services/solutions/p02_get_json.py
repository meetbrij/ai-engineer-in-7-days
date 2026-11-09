"""P02 - A get_json Helper  [Easy]  - SOLUTION

Original problem (not from LeetCode).

Every team writes this helper eventually: call an endpoint, return the JSON,
and turn every way it can fail into ONE exception type with a clear message.

get_json(client, path, params=None) does client.get(path, params=params) and:
  - 2xx with a JSON body          -> return the parsed JSON (dict or list)
  - 4xx/5xx                       -> ApiError(status=<code>, message=...) where
                                     message is the body's "error" field if the
                                     body is JSON with that key, else the raw
                                     text (stripped), else "HTTP <code>" if the
                                     body is empty
  - 2xx but not valid JSON        -> ApiError(status=<code>, message="invalid JSON")
  - httpx.TimeoutException        -> ApiError(status=None, message="timeout")
  - any other httpx.RequestError  -> ApiError(status=None, message="network error")
Raise ApiError `from` the original exception where there is one.

ApiError is defined below with .status and .message attributes.
The tests build `client` with httpx.MockTransport. Look at them to see the
fake server for each case.

Concepts: httpx.Client, status codes, response.json(), exception mapping.

Run the tests:
    uv run pytest day3_apis_and_services/solutions/p02_get_json.py
"""

import httpx
import pytest


class ApiError(Exception):
    def __init__(self, status: int | None, message: str):
        super().__init__(f"[{status}] {message}")
        self.status = status
        self.message = message


def _error_message(response: httpx.Response) -> str:
    try:
        body = response.json()
    except ValueError:
        body = None
    if isinstance(body, dict) and "error" in body:
        return str(body["error"])
    return response.text.strip() or f"HTTP {response.status_code}"


def get_json(
    client: httpx.Client, path: str, params: dict | None = None
) -> dict | list:
    try:
        response = client.get(path, params=params)
    except httpx.TimeoutException as exc:  # subclass of RequestError: catch first
        raise ApiError(None, "timeout") from exc
    except httpx.RequestError as exc:
        raise ApiError(None, "network error") from exc

    if not response.is_success:
        raise ApiError(response.status_code, _error_message(response))
    try:
        return response.json()
    except ValueError as exc:  # json.JSONDecodeError is a ValueError
        raise ApiError(response.status_code, "invalid JSON") from exc


# --- Tests: don't edit below this line ---------------------------------------


def make_client(handler) -> httpx.Client:
    return httpx.Client(
        base_url="https://api.example", transport=httpx.MockTransport(handler)
    )


def test_success_returns_json_and_sends_params():
    seen = {}

    def handler(request):
        seen["url"] = str(request.url)
        return httpx.Response(200, json={"items": [1, 2]})

    assert get_json(make_client(handler), "/orders", {"status": "open"}) == {
        "items": [1, 2]
    }
    assert seen["url"] == "https://api.example/orders?status=open"


def test_json_list_body():
    client = make_client(lambda r: httpx.Response(200, json=[{"id": 1}]))
    assert get_json(client, "/x") == [{"id": 1}]


@pytest.mark.parametrize(
    ("response", "status", "message"),
    [
        (
            httpx.Response(404, json={"error": "order not found"}),
            404,
            "order not found",
        ),
        (
            httpx.Response(500, text="  Internal Server Error \n"),
            500,
            "Internal Server Error",
        ),
        (httpx.Response(503), 503, "HTTP 503"),
        (httpx.Response(400, json={"detail": "bad"}), 400, '{"detail":"bad"}'),
    ],
)
def test_http_errors(response, status, message):
    with pytest.raises(ApiError) as info:
        get_json(make_client(lambda r: response), "/x")
    assert (info.value.status, info.value.message) == (status, message)


def test_invalid_json():
    client = make_client(lambda r: httpx.Response(200, text="<html>oops</html>"))
    with pytest.raises(ApiError) as info:
        get_json(client, "/x")
    assert (info.value.status, info.value.message) == (200, "invalid JSON")
    assert info.value.__cause__ is not None


def test_timeout():
    def handler(request):
        raise httpx.ReadTimeout("slow", request=request)

    with pytest.raises(ApiError) as info:
        get_json(make_client(handler), "/x")
    assert (info.value.status, info.value.message) == (None, "timeout")
    assert isinstance(info.value.__cause__, httpx.ReadTimeout)


def test_network_error():
    def handler(request):
        raise httpx.ConnectError("refused", request=request)

    with pytest.raises(ApiError) as info:
        get_json(make_client(handler), "/x")
    assert (info.value.status, info.value.message) == (None, "network error")
