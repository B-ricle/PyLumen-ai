"""Examples mode: shows a worked, runnable example of what the student asks for."""

from tutor.common import run_mode

TEXT_FIELDS = ["summary", "example_code", "example_output", "walkthrough", "assumptions", "try_next"]

SCHEMA = {
    "type": "object",
    "properties": {
        "on_topic": {"type": "boolean", "description": "False if the request is not about learning Python."},
        "summary": {"type": "string", "description": "One or two sentences on what the example shows."},
        "example_code": {"type": "string", "description": "Runnable Python. Plain code, no markdown fences."},
        "example_output": {"type": "string", "description": "Exactly what example_code prints when run."},
        "walkthrough": {"type": "string", "description": "What the code does, in order, for a beginner. Markdown allowed."},
        "assumptions": {"type": "string", "description": "Assumptions the code makes about its data, or that there are none."},
        "try_next": {"type": "string", "description": "One small change to try, and what to expect."},
    },
    "required": ["on_topic"] + TEXT_FIELDS,
    "additionalProperties": False,
}


def examples(request, **context):
    return run_mode("examples", request, SCHEMA, TEXT_FIELDS, **context)
