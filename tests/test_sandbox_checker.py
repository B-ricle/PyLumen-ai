"""Tests for checker.py, the exercise answer key, and the real Docker sandbox."""

import pytest

import checker
from services import llm, sandbox
from tutor import exercises

CALLS = ["add(2, 3)", "add(-1, 1)"]
EXPECTED = ["5", "0"]


def run(status="ok", results=None, load_error=None):
    return {"status": status, "load_error": load_error,
            "results": results if results is not None else [None, None], "output": "", "latency_s": 0.4}


# ---------- checker (no Docker) ----------

def test_grade_correct():
    graded = checker.grade(CALLS, EXPECTED, run(results=[{"repr": "5"}, {"repr": " 0 \n"}]))
    assert graded["result"] == "correct"  # only leading/trailing whitespace is ignored


def test_grade_incorrect():
    graded = checker.grade(CALLS, EXPECTED, run(results=[{"repr": "5"}, {"repr": "1"}]))
    assert graded["result"] == "incorrect"
    assert [t["passed"] for t in graded["tests"]] == [True, False]


def test_grade_crash_and_limits():
    assert checker.grade(CALLS, EXPECTED, run(load_error="SyntaxError: x"))["result"] == "code_error"
    assert checker.grade(CALLS, EXPECTED, run(results=[{"error": "ZeroDivisionError"}, None]))["result"] == "code_error"
    assert checker.grade(CALLS, EXPECTED, run(status="timeout"))["result"] == "code_timeout"
    assert checker.grade(CALLS, EXPECTED, run(status="memory"))["result"] == "code_memory"
    assert checker.grade(CALLS, EXPECTED, run(status="unavailable"))["result"] == "unavailable"
    # Docker being slow to start is not the student's loop running forever.
    assert checker.grade(CALLS, EXPECTED, run(status="slow_start"))["result"] == "sandbox_slow"


# ---------- exercise answer key (fake sandbox) ----------

EXERCISE = {"on_topic": True, "summary": "s", "title": "Add", "concepts": ["functions"],
            "problem": "Write add(a, b).", "function_signature": "def add(a, b):",
            "test_cases": [{"call": "add(2, 3)", "expected": "5"}, {"call": "add(-1, 1)", "expected": "1"}],
            "hints": ["h1", "h2"], "reference_solution": "def add(a, b):\n    return a + b"}


def ok_result():
    return llm.make_result(ok=True, data=EXERCISE)


def test_answer_key_comes_from_running_the_reference(monkeypatch):
    monkeypatch.setattr(sandbox, "run_tests", lambda code, calls: run(results=[{"repr": "5"}, {"repr": "0"}]))
    result = exercises.verify_with_reference(ok_result(), {})
    assert result["answer_key"] == "reference_run"
    # The model claimed add(-1, 1) == 1; the real reference returns 0, and 0 wins.
    assert [c["expected"] for c in result["data"]["test_cases"]] == ["5", "0"]
    assert result["model_expected_mismatches"] == 1


def test_broken_reference_is_a_retryable_failure(monkeypatch):
    monkeypatch.setattr(sandbox, "run_tests", lambda code, calls: run(load_error="NameError: x"))
    result = exercises.verify_with_reference(ok_result(), {})
    assert result["error_code"] == "reference_failed"
    assert result["retryable"] is True


def test_without_docker_the_key_is_marked_unverified():
    result = exercises.verify_with_reference(ok_result(), {})  # conftest makes Docker unavailable
    assert result["answer_key"] == "model_unverified"


def test_exercise_mode_retries_when_reference_fails(monkeypatch):
    runs = iter([run(load_error="NameError: x"), run(results=[{"repr": "5"}, {"repr": "0"}])])
    monkeypatch.setattr(sandbox, "run_tests", lambda code, calls: next(runs))
    monkeypatch.setattr(llm, "call_model", lambda s, m, schema: ok_result())
    result = exercises.exercises("practice functions")
    assert result["ok"] is True
    assert result["attempts"] == 2


# ---------- real Docker sandbox ----------

@pytest.mark.docker
@pytest.mark.parametrize("code, expected_result", [
    ("def add(a, b):\n    return a + b", "correct"),
    ("def add(a, b):\n    return a - b", "incorrect"),
    ("def add(a, b)\n    return a + b", "code_error"),
    ("def add(a, b):\n    while True: pass", "code_timeout"),
    ("x = ' ' * (500 * 1024 * 1024)\ndef add(a, b): return a + b", "code_memory"),
])
def test_real_sandbox_grades_student_code(code, expected_result):
    graded = checker.grade(CALLS, EXPECTED, sandbox.run_tests(code, CALLS))
    assert graded["result"] == expected_result


@pytest.mark.docker
def test_real_sandbox_is_locked_down():
    probe = (
        "import os, socket\n"
        "def add(a, b):\n"
        "    findings = []\n"
        "    if os.environ.get('ANTHROPIC_API_KEY'): findings.append('key visible')\n"
        "    try:\n"
        "        socket.create_connection(('1.1.1.1', 80), timeout=2); findings.append('network')\n"
        "    except OSError: pass\n"
        "    try:\n"
        "        open('/hacked', 'w'); findings.append('writable')\n"
        "    except OSError: pass\n"
        "    if os.getuid() == 0: findings.append('root')\n"
        "    return findings\n"
    )
    result = sandbox.run_tests(probe, ["add(1, 2)"])
    assert result["results"][0] == {"repr": "[]"}
