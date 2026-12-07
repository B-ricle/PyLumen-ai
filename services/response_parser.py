"""Checks a structured response for content, not just shape.

Structured outputs guarantee every required field exists. They do not
guarantee the field says anything, so an empty or blank field still fails.
"""


def find_empty_fields(data, fields):
    """Return the names of fields that are missing, blank, or only whitespace."""
    return [name for name in fields if not str(data.get(name) or "").strip()]
