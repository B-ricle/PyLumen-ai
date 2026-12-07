"""Tests for services/llm.py using a fake client. No real API calls, no key needed."""

from types import SimpleNamespace

import anthropic
import httpx2
import pytest

import config
from services import llm

REQUEST = httpx2.Request("POST", "https://api.anthropic.com/v1/messages")
SCHEMA = {"type": "object"}


def fake_response(stop_reason="end_turn", text='{"answer": "hi"}', in_tokens=1000, out_tokens=2000):
    return SimpleNamespace(
        stop_reason=stop_reason,
        usage=SimpleNamespace(input_tokens=in_tokens, output_tokens=out_tokens),
        content=[SimpleNamespace(type="text", text=text)],
        _request_id="req_test",
    )


def use_fake_client(monkeypatch, *, returns=None, raises=None):
    def create(**kwargs):
        if raises is not None:
            raise raises
        return returns

    client = SimpleNamespace(messages=SimpleNamespace(create=create))
    monkeypatch.setattr(llm, "_get_client", lambda: client)


def status_error(cls, status, message="error", headers=None):
    response = httpx2.Response(status, request=REQUEST, headers=headers or {})
    return cls(message, response=response, body=None)


def call():
    return llm.call_model("system", [{"role": "user", "content": "hi"}], SCHEMA)


def test_success_returns_parsed_json_and_cost(monkeypatch):
    use_fake_client(monkeypatch, returns=fake_response())
    result = call()
    assert result["ok"] is True
    assert result["data"] == {"answer": "hi"}
    assert result["error_code"] is None
    # 1000 * 0.10/1M + 2000 * 0.50/1M
    assert result["cost_usd"] == pytest.approx(0.0011)


@pytest.mark.parametrize(
    "exc, code, retryable",
    [
        (anthropic.APITimeoutError(request=REQUEST), "timeout", True),
        (anthropic.APIConnectionError(request=REQUEST), "connection_error", True),
        (status_error(anthropic.InternalServerError, 503), "server_error", True),
        (status_error(anthropic.AuthenticationError, 401), "auth", False),
        (status_error(anthropic.NotFoundError, 404), "bad_request", False),
        (ValueError("something odd"), "unknown", False),
    ],
)
def test_exceptions_map_to_error_codes(monkeypatch, exc, code, retryable):
    use_fake_client(monkeypatch, raises=exc)
    result = call()
    assert result["ok"] is False
    assert result["error_code"] == code
    assert result["retryable"] is retryable
    assert result["input_tokens"] is None  # N/A, not zero


def test_rate_limit_keeps_retry_after(monkeypatch):
    exc = status_error(anthropic.RateLimitError, 429, headers={"retry-after": "5"})
    use_fake_client(monkeypatch, raises=exc)
    result = call()
    assert result["error_code"] == "rate_limit"
    assert result["retry_after_s"] == 5.0


def test_billing_400_is_told_apart_from_other_400s(monkeypatch):
    billing = status_error(
        anthropic.BadRequestError, 400, "Your credit balance is too low to access the API."
    )
    use_fake_client(monkeypatch, raises=billing)
    assert call()["error_code"] == "billing"

    other = status_error(anthropic.BadRequestError, 400, "messages: field required")
    use_fake_client(monkeypatch, raises=other)
    result = call()
    assert result["error_code"] == "bad_request"
    assert "field required" in result["raw_error"]


@pytest.mark.parametrize("stop_reason, code", [("max_tokens", "truncated"), ("refusal", "refusal")])
def test_http_200_failures_are_caught(monkeypatch, stop_reason, code):
    use_fake_client(monkeypatch, returns=fake_response(stop_reason=stop_reason))
    result = call()
    assert result["error_code"] == code
    assert result["retryable"] is False
    assert result["output_tokens"] == 2000  # tokens were still spent and must be logged


def test_missing_api_key_fails_clearly(monkeypatch):
    monkeypatch.setattr(config, "API_KEY", None)
    with pytest.raises(RuntimeError, match="ANTHROPIC_API_KEY"):
        llm.require_api_key()


def test_every_error_code_has_a_retry_rule():
    assert set(llm.ERROR_CODES) == {
        "timeout", "connection_error", "rate_limit", "server_error", "auth", "billing",
        "bad_request", "truncated", "refusal", "empty_field", "reference_failed", "unknown",
    }
