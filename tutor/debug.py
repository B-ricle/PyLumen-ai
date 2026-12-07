"""Debug mode: helps the student find and understand a bug, without rewriting their program.

Never receives a reference solution (design decision: hints never see the answer).
"""

from tutor.common import run_mode

TEXT_FIELDS = ["summary", "where", "what_happens", "why", "how_to_fix", "check_your_fix"]

SCHEMA = {
    "type": "object",
    "properties": {
        "on_topic": {"type": "boolean", "description": "False if the message is not about Python code."},
        "bug_type": {
            "type": "string",
            "enum": ["syntax_error", "runtime_error", "logic_error", "none", "not_enough_information"],
        },
        "summary": {"type": "string", "description": "One encouraging sentence, then the problem in one line."},
        "where": {"type": "string", "description": "The line that causes the problem."},
        "what_happens": {"type": "string", "description": "What the student sees, including any error message."},
        "why": {"type": "string", "description": "The cause, in plain words."},
        "how_to_fix": {"type": "string", "description": "The change, showing only the corrected line or lines."},
        "check_your_fix": {"type": "string", "description": "What the program should do or print once fixed."},
    },
    "required": ["on_topic", "bug_type"] + TEXT_FIELDS,
    "additionalProperties": False,
}


def debug(message, **context):
    return run_mode("debug", message, SCHEMA, TEXT_FIELDS, **context)
