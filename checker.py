"""Compares output to expected output. Does not run code and does not call the model.

Comparison strips leading and trailing whitespace and nothing else
(design decision 4), so it stays predictable.
"""


def same(expected, actual):
    return expected.strip() == actual.strip()


def grade(calls, expected, run):
    """Grade a sandbox.run_tests() result against the answer key.

    Returns {"result", "load_error", "tests"}. result is one of:
      correct, incorrect   the code ran; all / not all tests passed
      code_error           the code crashed while loading or on a test
      code_timeout         the code ran too long
      code_memory          the code used too much memory
      sandbox_slow         the sandbox took too long to start; not the student's fault
      unavailable          the sandbox is not running
    """
    tests = []
    for call, want, got in zip(calls, expected, run["results"]):
        if got is None:
            actual, passed = "(did not run)", False
        elif "error" in got:
            actual, passed = got["error"], False
        else:
            actual, passed = got["repr"], same(want, got["repr"])
        tests.append({"call": call, "expected": want, "actual": actual, "passed": passed})

    crashed = run["load_error"] or any(r and "error" in r for r in run["results"])
    if run["status"] == "unavailable":
        result = "unavailable"
    elif run["status"] == "slow_start":
        result = "sandbox_slow"
    elif run["status"] == "timeout":
        result = "code_timeout"
    elif run["status"] == "memory":
        result = "code_memory"
    elif crashed or run["status"] == "error":
        result = "code_error"
    elif all(t["passed"] for t in tests):
        result = "correct"
    else:
        result = "incorrect"
    return {"result": result, "load_error": run["load_error"], "tests": tests}
