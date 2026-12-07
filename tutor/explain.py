"""Explain mode: answers a student's question about a Python concept."""

from tutor.common import run_mode

TEXT_FIELDS = ["summary", "explanation", "example_code", "example_output", "common_mistake"]

# Field order matters: the model writes fields in this order, so the short
# answer comes first and the code is written before its output.
SCHEMA = {
    "type": "object",
    "properties": {
        "on_topic": {
            "type": "boolean",
            "description": "False if the question is not about learning Python.",
        },
        "summary": {
            "type": "string",
            "description": "The answer in one or two plain sentences.",
        },
        "explanation": {
            "type": "string",
            "description": "Step-by-step explanation for a beginner. Markdown allowed. "
            "Keep code snippets here to a few lines; the full example goes in example_code.",
        },
        "example_code": {
            "type": "string",
            "description": "A short, runnable Python example. Plain code, no markdown fences.",
        },
        "example_output": {
            "type": "string",
            "description": "Exactly what example_code prints when run.",
        },
        "common_mistake": {
            "type": "string",
            "description": "One mistake beginners really make with this concept, and how to avoid it.",
        },
    },
    "required": ["on_topic"] + TEXT_FIELDS,
    "additionalProperties": False,
}


def explain(question, **context):
    return run_mode("explain", question, SCHEMA, TEXT_FIELDS, **context)
