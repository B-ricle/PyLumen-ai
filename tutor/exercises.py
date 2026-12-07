"""Exercises mode: writes a practice exercise with test cases.

The reference solution is generated so the model checks its own test cases,
but it is never shown to the student (see app.py) and never logged.
"""

from tutor.common import run_mode

TEXT_FIELDS = ["summary", "title", "problem", "function_signature", "test_cases", "hints",
               "reference_solution"]

SCHEMA = {
    "type": "object",
    "properties": {
        "on_topic": {"type": "boolean", "description": "False if the request is not about practising Python."},
        "summary": {"type": "string", "description": "One sentence on what the student will practise."},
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
                    "expected": {"type": "string", "description": "The return value as Python shows it."},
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


def exercises(request, **context):
    return run_mode("exercises", request, SCHEMA, TEXT_FIELDS, **context)
