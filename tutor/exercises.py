"""Exercises mode: writes a practice exercise with test cases.

The model writes the exercise, a reference solution and test calls. The app
runs the reference in the Docker sandbox, and the values it actually returns
become the answer key (design decision 3), so the key comes from running
code, not from trusting the model. If the reference fails to run, that
attempt fails and is retried.

The reference solution is never shown to the student, never stored in
session state, and never logged.
"""

import checker
import logger
from services import llm, sandbox
from tutor.common import run_mode

TEXT_FIELDS = ["summary", "title", "problem", "function_signature", "test_cases", "hints",
               "reference_solution"]

SCHEMA = {
    "type": "object",
    "properties": {
        "on_topic": {"type": "boolean", "description": "False if the request is not about practicing Python."},
        "summary": {"type": "string", "description": "One sentence on what the student will practice."},
        "title": {"type": "string"},
        "concepts": {"type": "array", "items": {"type": "string"}},
        "problem": {"type": "string", "description": "What to build: inputs, output, rules. Markdown allowed."},
        "function_signature": {"type": "string", "description": "e.g. def count_vowels(text):"},
        "test_cases": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "call": {"type": "string", "description": "e.g. count_vowels('hello')"},
                    "expected": {"type": "string", "description": "The return value as Python's repr() shows it."},
                },
                "required": ["call", "expected"],
                "additionalProperties": False,
            },
        },
        "hints": {"type": "array", "items": {"type": "string"}},
        "reference_solution": {"type": "string", "description": "Private. Never shown to the student."},
    },
    "required": ["on_topic", "summary", "title", "concepts", "problem", "function_signature",
                 "test_cases", "hints", "reference_solution"],
    "additionalProperties": False,
}


def verify_with_reference(result, context):
    """Run the reference solution; replace the model's expected values with real ones."""
    data = result["data"]
    if not data.get("on_topic", True):
        return result

    calls = [case["call"] for case in data["test_cases"]]
    run = sandbox.run_tests(data["reference_solution"], calls)
    logger.write({
        "kind": "reference_solution_run",
        **{k: context.get(k) for k in ("run_id", "session_id", "request_id", "eval_case_id", "attempt")},
        "status": run["status"],
        "latency_s": run["latency_s"],
    })

    if run["status"] == "unavailable":
        # No Docker: keep the model's values but say they are unverified.
        return {**result, "answer_key": "model_unverified", "model_expected_mismatches": None}

    problems = []
    if run["status"] != "ok":
        problems.append(f"status {run['status']}")
    if run["load_error"]:
        problems.append(run["load_error"])
    for call, got in zip(calls, run["results"]):
        if got is None or "error" in got:
            problems.append(f"{call}: {got['error'] if got else 'did not run'}")
    if problems:
        return llm.make_result(**{**result, "error_code": "reference_failed",
                                  "raw_error": "; ".join(problems)[:500]})

    mismatches = 0
    verified = []
    for case, got in zip(data["test_cases"], run["results"]):
        if not checker.same(case["expected"], got["repr"]):
            mismatches += 1
        verified.append({"call": case["call"], "expected": got["repr"], "model_expected": case["expected"]})
    return {**result, "data": {**data, "test_cases": verified},
            "answer_key": "reference_run", "model_expected_mismatches": mismatches}


def exercises(request, **context):
    return run_mode("exercises", request, SCHEMA, TEXT_FIELDS, validate=verify_with_reference, **context)


def check_answer(exercise, student_code, session_id=None):
    """Run the student's code against the stored answer key. Never regenerates it (decision 5)."""
    calls = [case["call"] for case in exercise["test_cases"]]
    expected = [case["expected"] for case in exercise["test_cases"]]
    graded = checker.grade(calls, expected, sandbox.run_tests(student_code, calls))
    logger.write({"kind": "student_code_check", "session_id": session_id,
                  "exercise_title": exercise["title"], "result": graded["result"],
                  "tests_passed": sum(t["passed"] for t in graded["tests"]),
                  "tests_total": len(graded["tests"])})
    return graded
