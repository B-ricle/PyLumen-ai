"""Runs any tutor mode: build prompt, call the model with retries, check, log."""

import uuid

import config
import logger
from services import llm, prompt_builder, response_parser, retry_controller


def _check_fields(result, text_fields):
    """Turn a response with blank fields into an empty_field error.

    Off-topic answers only fill in `summary`, so they skip the check.
    """
    if result["ok"] and result["data"].get("on_topic", True):
        empty = response_parser.find_empty_fields(result["data"], text_fields)
        if empty:
            return llm.make_result(
                **{**result, "error_code": "empty_field", "raw_error": "Empty: " + ", ".join(empty)}
            )
    return result


def run_mode(mode, user_text, schema, text_fields, *, session_id="none", run_id="app",
             eval_case_id=None, topic=None, validate=None):
    """Return the final result dict, plus totals across all attempts.

    `validate(result, context)`, if given, runs after the field check on every
    attempt and may turn a response into a (possibly retryable) error.
    """
    system = prompt_builder.load_prompt(f"{mode}_system")
    messages = prompt_builder.build_messages("student_message", user_text)
    request_id = uuid.uuid4().hex[:12]
    context = {
        "run_id": run_id,
        "session_id": session_id,
        "request_id": request_id,
        "mode": mode,
        "topic": topic,
        "eval_case_id": eval_case_id,
    }

    def attempt(number):
        result = _check_fields(llm.call_model(system, messages, schema), text_fields)
        if validate is not None and result["ok"]:
            result = validate(result, {**context, "attempt": number})
        logger.write({
            "kind": "claude_request",
            **context,
            "attempt": number,
            "model": config.MODEL,
            "effort": config.EFFORT,
            "max_tokens": config.MAX_TOKENS,
            "outcome": "passed" if result["ok"] else "failed",
            **{k: result[k] for k in (
                "error_code", "retryable", "raw_error", "stop_reason", "input_tokens",
                "output_tokens", "cost_usd", "latency_s", "anthropic_request_id",
            )},
        })
        return result

    attempts = retry_controller.run_with_retries(attempt)

    def total(key):
        values = [a[key] for a in attempts if a[key] is not None]
        return sum(values) if values else None

    final = {
        **attempts[-1],
        "attempts": len(attempts),
        "total_input_tokens": total("input_tokens"),
        "total_output_tokens": total("output_tokens"),
        "total_cost_usd": total("cost_usd"),
        "total_latency_s": total("latency_s"),
    }
    logger.write({
        "kind": "claude_request",
        **context,
        "attempt": "final",
        "outcome": "passed" if final["ok"] else "fallback_shown",
        "error_code": final["error_code"],
        "attempts": final["attempts"],
        "input_tokens": final["total_input_tokens"],
        "output_tokens": final["total_output_tokens"],
        "cost_usd": final["total_cost_usd"],
        "latency_s": final["total_latency_s"],
    })
    return final
