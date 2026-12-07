"""Checks a structured response for content, not just shape.

Structured outputs guarantee every required field exists. They do not
guarantee the field says anything, so an empty or blank field still fails.
"""


def _is_empty(value):
    if value is None:
        return True
    if isinstance(value, (list, dict)):
        return len(value) == 0
    return not str(value).strip()


def find_empty_fields(data, fields):
    """Return the names of fields that are missing, blank, or empty lists."""
    return [name for name in fields if _is_empty(data.get(name))]
