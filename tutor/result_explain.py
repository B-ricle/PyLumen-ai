"""Explain my result: a short explanation of why Check Answer failed.

Kept separate from Feedback mode on purpose. Feedback is a full marking
(verdict, strengths, issues, suggestion, concept); here the student is
mid-attempt and needs two sentences. The checker has already decided the
result, so there is no verdict field: the tutor can only explain.
"""

from tutor.common import run_mode

TEXT_FIELDS = ["what_went_wrong", "try_this"]

SCHEMA = {
    "type": "object",
    "properties": {
        "on_topic": {"type": "boolean", "description": "False if the message is not an exercise with code."},
        "what_went_wrong": {"type": "string",
                            "description": "One or two short sentences: what the code does differently, with one failing test."},
        "try_this": {"type": "string",
                     "description": "One short sentence: where to look and what to change, without the corrected code."},
    },
    "required": ["on_topic", "what_went_wrong", "try_this"],
    "additionalProperties": False,
}


def result_explain(message, **context):
    return run_mode("result_explain", message, SCHEMA, TEXT_FIELDS, **context)
