"""Feedback mode: marks a student's solution to an assignment they paste in."""

from tutor.common import run_mode

TEXT_FIELDS = ["summary", "strengths", "issues", "suggestion", "concept_to_review"]

SCHEMA = {
    "type": "object",
    "properties": {
        "on_topic": {"type": "boolean", "description": "False if the message is not an assignment with code."},
        "verdict": {"type": "string", "enum": ["correct", "partially_correct", "incorrect"]},
        "summary": {"type": "string", "description": "The verdict in one or two kind, plain sentences."},
        "failing_case": {
            "type": "object",
            "description": "One input the code gets wrong, or 'none' in every field if it is correct.",
            "properties": {
                "input": {"type": "string"},
                "expected": {"type": "string"},
                "actual": {"type": "string"},
            },
            "required": ["input", "expected", "actual"],
            "additionalProperties": False,
        },
        "strengths": {"type": "string", "description": "What the student genuinely did well."},
        "issues": {"type": "string", "description": "What goes wrong and why, or that nothing does."},
        "suggestion": {"type": "string", "description": "What to change and why, without the full solution."},
        "concept_to_review": {"type": "string", "description": "The one idea to study next, and why."},
    },
    "required": ["on_topic", "verdict", "summary", "failing_case", "strengths", "issues",
                 "suggestion", "concept_to_review"],
    "additionalProperties": False,
}


def feedback(submission, **context):
    return run_mode("feedback", submission, SCHEMA, TEXT_FIELDS, **context)
