"""The only module that calls the Anthropic API.

call_model() never raises for API problems. It always returns a result dict:

    ok            True if `data` holds a usable response
    data          the parsed JSON response (dict), or None
    error_code    None, or one of ERROR_CODES below
    retryable     True/False when there is an error, otherwise None
    raw_error     the API's message, kept for bad_request, billing and unknown
    stop_reason   why the model stopped, when a response came back
    input_tokens, output_tokens, cost_usd   None when no response came back
    latency_s     wall-clock seconds for this one call
    retry_after_s seconds the API asked us to wait (rate limits only)
    anthropic_request_id   quote this if you ever contact Anthropic support

The retry controller reads `retryable`; this module never retries itself.
"""

import json
import time
import traceback

import anthropic

import config

# error code -> retryable
ERROR_CODES = {
    "timeout": True,
    "connection_error": True,
    "rate_limit": True,
    "server_error": True,
    "auth": False,
    "billing": False,
    "bad_request": False,
    "truncated": False,
    "refusal": False,
    "empty_field": True,
    "reference_failed": True,  # an exercise's reference solution didn't run cleanly
    "unknown": False,
}

_client = None


def require_api_key():
    """Fail loudly at startup instead of on the first student click."""
    if not config.API_KEY:
        raise RuntimeError(
            "ANTHROPIC_API_KEY is not set. Add it to your .env file "
            "(see the README). Never put the key in code."
        )


def _get_client():
    global _client
    if _client is None:
        require_api_key()
        _client = anthropic.Anthropic(
            api_key=config.API_KEY,
            max_retries=0,  # the retry controller owns retries (design decision 8)
            timeout=config.CALL_TIMEOUT_SECONDS,
        )
    return _client


def _cost(input_tokens, output_tokens):
    return (
        input_tokens * config.INPUT_TOKEN_PRICE_PER_MILLION
        + output_tokens * config.OUTPUT_TOKEN_PRICE_PER_MILLION
    ) / 1_000_000


def make_result(**fields):
    """Build a result dict with every key present. Also used by tutor modules."""
    result = {
        "ok": False,
        "data": None,
        "error_code": None,
        "retryable": None,
        "raw_error": None,
        "stop_reason": None,
        "input_tokens": None,
        "output_tokens": None,
        "cost_usd": None,
        "latency_s": None,
        "retry_after_s": None,
        "anthropic_request_id": None,
    }
    result.update(fields)
    if result["error_code"] is not None:
        result["ok"] = False
        result["retryable"] = ERROR_CODES[result["error_code"]]
    return result


def _error_from_exception(exc):
    """Sort an SDK exception into one of our error codes.

    Order matters: APITimeoutError is a subclass of APIConnectionError,
    so it must be checked first.
    """
    if isinstance(exc, anthropic.APITimeoutError):
        return {"error_code": "timeout"}
    if isinstance(exc, anthropic.APIConnectionError):
        return {"error_code": "connection_error"}
    if isinstance(exc, anthropic.RateLimitError):
        retry_after = exc.response.headers.get("retry-after")
        try:
            retry_after = float(retry_after) if retry_after else None
        except ValueError:
            retry_after = None
        return {"error_code": "rate_limit", "retry_after_s": retry_after}
    if isinstance(exc, (anthropic.AuthenticationError, anthropic.PermissionDeniedError)):
        return {"error_code": "auth"}
    if isinstance(exc, anthropic.BadRequestError):
        # Anthropic sends billing problems as 400s too; the message is the only
        # way to tell them apart. Keep the raw message so we notice if it changes.
        message = str(exc.message)
        code = "billing" if "credit balance" in message.lower() else "bad_request"
        return {"error_code": code, "raw_error": message}
    if isinstance(exc, anthropic.APIStatusError):
        if exc.status_code >= 500:
            return {"error_code": "server_error"}
        # Includes 404 (usually a typo in the model name): not retryable.
        return {"error_code": "bad_request", "raw_error": f"{exc.status_code}: {exc.message}"}
    return {"error_code": "unknown", "raw_error": traceback.format_exc()}


def call_model(system, messages, schema):
    """Send one request and return a result dict (see module docstring).

    `schema` is a JSON schema; structured outputs make the API return JSON
    that matches it, so every required field is present.
    """
    client = _get_client()
    start = time.monotonic()
    try:
        response = client.messages.create(
            model=config.MODEL,
            max_tokens=config.MAX_TOKENS,
            system=system,
            messages=messages,
            output_config={
                "effort": config.EFFORT,
                "format": {"type": "json_schema", "schema": schema},
            },
        )
    except Exception as exc:  # every exception is sorted into a code below
        return make_result(latency_s=time.monotonic() - start, **_error_from_exception(exc))

    usage = response.usage
    common = {
        "stop_reason": response.stop_reason,
        "input_tokens": usage.input_tokens,
        "output_tokens": usage.output_tokens,
        "cost_usd": _cost(usage.input_tokens, usage.output_tokens),
        "latency_s": time.monotonic() - start,
        "anthropic_request_id": getattr(response, "_request_id", None),
    }

    # These two arrive as HTTP 200, so no exception catches them.
    if response.stop_reason == "max_tokens":
        return make_result(error_code="truncated", **common)
    if response.stop_reason == "refusal":
        return make_result(error_code="refusal", **common)

    text = next((b.text for b in response.content if b.type == "text"), None)
    try:
        data = json.loads(text)
    except (TypeError, json.JSONDecodeError):
        return make_result(
            error_code="unknown", raw_error=f"Response was not valid JSON: {text!r}", **common
        )

    return make_result(ok=True, data=data, **common)