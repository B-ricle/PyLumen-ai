"""Tests for the ready-made practice problems, the print/return hint, and
the 'Explain my result' request."""

import pytest

import checker
import problem_bank
from services import sandbox
from tests.problem_bank_solutions import SOLUTIONS
from tutor import exercises, result_explain

PROBLEMS = problem_bank.load()


def test_every_problem_is_complete_and_has_no_solution():
    ids = [p["id"] for p in PROBLEMS]
    assert len(ids) == len(set(ids))
    for problem in PROBLEMS:
        for field in ("id", "topic", "level", "title", "concepts", "problem",
                      "function_signature", "test_cases", "hints"):
            assert problem[field], (problem["id"], field)
        assert "reference_solution" not in problem
        assert problem["function_signature"].startswith("def ")
        assert set(ids) == set(SOLUTIONS)


@pytest.mark.docker
@pytest.mark.parametrize("problem", PROBLEMS, ids=lambda p: p["id"])
def test_bank_answer_key_matches_running_the_solution(problem):
    calls = [case["call"] for case in problem["test_cases"]]
    expected = [case["expected"] for case in problem["test_cases"]]
    graded = checker.grade(calls, expected, sandbox.run_tests(SOLUTIONS[problem["id"]], calls))
    assert graded["result"] == "correct", graded["tests"]


@pytest.mark.docker
def test_starter_code_runs_but_fails():
    """The editor starts with the signature and `pass`: it must load, and fail the tests."""
    problem = PROBLEMS[0]
    starter = f"{problem['function_signature']}\n    # Write your code here\n    pass\n"
    calls = [case["call"] for case in problem["test_cases"]]
    expected = [case["expected"] for case in problem["test_cases"]]
    assert checker.grade(calls, expected, sandbox.run_tests(starter, calls))["result"] == "incorrect"


def run(results, output=""):
    return {"status": "ok", "load_error": None, "results": results, "output": output, "latency_s": 0.3}


def test_print_instead_of_return_gets_a_hint():
    graded = checker.grade(["greet('Ana')"], ["'Hello, Ana!'"],
                           run([{"repr": "None"}], output="Hello, Ana!"))
    assert graded["result"] == "incorrect"
    assert "return" in graded["hint"]


def test_no_hint_when_the_value_is_returned_or_not_printed():
    assert checker.grade(["f()"], ["5"], run([{"repr": "4"}], output="5"))["hint"] is None
    assert checker.grade(["f()"], ["5"], run([{"repr": "None"}], output="4"))["hint"] is None
    assert checker.grade(["f()"], ["None"], run([{"repr": "None"}], output="None"))["hint"] is None


def test_explain_result_sends_the_checker_facts_and_no_solution(monkeypatch):
    sent = {}
    monkeypatch.setattr(result_explain, "result_explain", lambda text, **kw: sent.setdefault("text", text))
    graded = {"load_error": None, "tests": [
        {"call": "total([1, 2])", "expected": "3", "actual": "None", "passed": False}]}
    exercises.explain_result(PROBLEMS[3], "def total(numbers):\n    print(sum(numbers))", graded)
    assert "total([1, 2]): expected 3, got None (failed)" in sent["text"]
    assert "print(sum(numbers))" in sent["text"]
    assert SOLUTIONS["total"] not in sent["text"]
