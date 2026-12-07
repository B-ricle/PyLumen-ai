"""Tests for all five modes, retries, logging, and the evaluation runner. No real API calls."""

import json

import pytest

import config
import logger
from evaluation import run_eval
from services import llm, prompt_builder
from tutor import debug, examples, exercises, explain, feedback, result_explain

MODULES = {
    "explain": explain,
    "examples": examples,
    "debug": debug,
    "exercises": exercises,
    "feedback": feedback,
    "result_explain": result_explain,
}

# One valid, on-topic response per mode.
GOOD = {
    "result_explain": {"on_topic": True, "what_went_wrong": "w", "try_this": "t"},
    "explain": {"on_topic": True, "summary": "s", "explanation": "e", "example_code": "print(1)",
                "example_output": "1", "common_mistake": "m"},
    "examples": {"on_topic": True, "summary": "s", "example_code": "print(1)", "example_output": "1",
                 "walkthrough": "w", "assumptions": "none", "try_next": "t"},
    "debug": {"on_topic": True, "bug_type": "logic_error", "summary": "s", "where": "line 2",
              "what_happens": "prints 0", "why": "starts at 0", "how_to_fix": "result = 1",
              "check_your_fix": "prints 120"},
    "exercises": {"on_topic": True, "summary": "s", "title": "t", "concepts": ["loops"],
                  "problem": "Write total(nums).", "function_signature": "def total(nums):",
                  "test_cases": [{"call": "total([1])", "expected": "1"}] * 3,
                  "hints": ["Start with 0.", "Add each one."],
                  "reference_solution": "def total(nums):\n    running_total = 0\n"
                                        "    for n in nums:\n        running_total += n\n"
                                        "    return running_total"},
    "feedback": {"on_topic": True, "verdict": "partially_correct", "summary": "s",
                 "failing_case": {"input": "[-8, -3, -12]", "expected": "-3", "actual": "0"},
                 "strengths": "s", "issues": "negative numbers fail", "suggestion": "s",
                 "concept_to_review": "c"},
}


def fake_call(responses):
    """Return each response in turn, as call_model would."""
    responses = list(responses)

    def call(system, messages, schema):
        return responses.pop(0)

    return call


def ok(data):
    return llm.make_result(ok=True, data=data, input_tokens=100, output_tokens=200,
                           cost_usd=0.0001, latency_s=1.0)


def walk(schema):
    yield schema
    for child in schema.get("properties", {}).values():
        yield from walk(child)
    if "items" in schema:
        yield from walk(schema["items"])


@pytest.mark.parametrize("mode", MODULES)
def test_schema_is_strict_everywhere(mode):
    """Structured outputs need every object to list all properties as required."""
    for node in walk(MODULES[mode].SCHEMA):
        if node.get("type") == "object":
            assert set(node["required"]) == set(node["properties"])
            assert node["additionalProperties"] is False


@pytest.mark.parametrize("mode", MODULES)
def test_prompt_loads_and_uses_the_tag(mode):
    assert "<student_message>" in prompt_builder.load_prompt(f"{mode}_system")


@pytest.mark.parametrize("mode", MODULES)
def test_each_mode_returns_good_response(monkeypatch, mode):
    monkeypatch.setattr(llm, "call_model", fake_call([ok(GOOD[mode])]))
    run = getattr(MODULES[mode], mode)
    result = run("question")
    assert result["ok"] is True
    assert result["attempts"] == 1


def test_empty_list_counts_as_empty(monkeypatch):
    bad = {**GOOD["exercises"], "hints": []}
    monkeypatch.setattr(llm, "call_model", fake_call([ok(bad)] * config.MAX_ATTEMPTS))
    result = exercises.exercises("practice loops")
    assert result["error_code"] == "empty_field"


def test_retryable_error_then_success_totals_both_attempts(monkeypatch):
    timeout = llm.make_result(error_code="timeout", latency_s=60.0)
    monkeypatch.setattr(llm, "call_model", fake_call([timeout, ok(GOOD["explain"])]))
    result = explain.explain("What is a loop?")
    assert result["ok"] is True
    assert result["attempts"] == 2
    assert result["total_latency_s"] == pytest.approx(61.0)
    assert result["total_input_tokens"] == 100  # the timeout spent none


def test_non_retryable_error_stops_immediately(monkeypatch):
    auth = llm.make_result(error_code="auth")
    monkeypatch.setattr(llm, "call_model", fake_call([auth]))
    result = explain.explain("What is a loop?")
    assert result["attempts"] == 1
    assert result["error_code"] == "auth"


def test_retries_stop_at_max_attempts(monkeypatch):
    errors = [llm.make_result(error_code="server_error", latency_s=0.1)] * 10
    monkeypatch.setattr(llm, "call_model", fake_call(errors))
    monkeypatch.setattr(config, "CALL_TIMEOUT_SECONDS", 1)
    assert explain.explain("q")["attempts"] == config.MAX_ATTEMPTS


def test_log_has_one_line_per_attempt_plus_final(monkeypatch):
    timeout = llm.make_result(error_code="timeout", latency_s=60.0)
    monkeypatch.setattr(llm, "call_model", fake_call([timeout, ok(GOOD["explain"])]))
    explain.explain("secret student text", session_id="abc", run_id="t")
    lines = [json.loads(l) for l in logger.LOG_PATH.read_text().splitlines()]
    assert [l["attempt"] for l in lines] == [1, 2, "final"]
    assert lines[0]["error_code"] == "timeout" and lines[0]["outcome"] == "failed"
    assert lines[-1]["outcome"] == "passed"
    assert len({l["request_id"] for l in lines}) == 1
    assert "secret student text" not in logger.LOG_PATH.read_text()  # never log student text


def test_reference_leak_is_detected():
    data = GOOD["exercises"]
    assert run_eval.reference_leaks(data) is False
    leaky = {**data, "hints": ["Try: running_total += n"]}
    assert run_eval.reference_leaks(leaky) is True


def test_eval_runner_builds_a_report(monkeypatch):
    cases = json.loads((run_eval.HERE / "test_cases.json").read_text())
    assert len(cases) == 15
    by_mode = {c["mode"]: GOOD[c["mode"]] for c in cases}
    monkeypatch.setattr(llm, "call_model", lambda s, m, schema: ok(
        next(d for mode, d in by_mode.items() if MODULES[mode].SCHEMA is schema)))
    rows = run_eval.run_cases(cases, "test-run", 1)
    report, cost = run_eval.build_report(rows, "test-run", 1)
    assert "| DB03 | 1 | valid |" in report
    assert report.count("| **Total** | /25 |") == 15
    assert cost == pytest.approx(15 * 0.0001)
