"""Ready-made practice problems, so students can see what is available and
practice without spending API credit.

Each problem has the same shape as a generated exercise (minus any reference
solution). Its expected values were produced by running a reference
solution in the sandbox; tests/test_problem_bank.py checks that they still are.
"""

import json
from pathlib import Path

BANK_PATH = Path(__file__).parent / "data" / "problem_bank.json"


def load():
    """All problems, in the order they appear in the bank."""
    problems = json.loads(BANK_PATH.read_text(encoding="utf-8"))
    for problem in problems:
        problem["answer_key"] = "reference_run"  # verified by tests/test_problem_bank.py
    return problems


def topics():
    """Topic names in bank order, without repeats."""
    return list(dict.fromkeys(p["topic"] for p in load()))
