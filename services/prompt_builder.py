"""Assembles prompts. Prompt wording lives in prompts/*.md so changes show in git."""

from pathlib import Path

PROMPTS_DIR = Path(__file__).resolve().parent.parent / "prompts"


def load_prompt(name):
    """Read prompts/<name>.md. Read on every call, so prompt edits apply without a restart."""
    return (PROMPTS_DIR / f"{name}.md").read_text(encoding="utf-8")


def wrap(tag, text):
    """Put student text inside <tag>...</tag>.

    A student could type the closing tag to "escape" the block and add their
    own instructions, so any copy of the closing tag inside the text is removed.
    """
    closing = f"</{tag}>"
    text = text.replace(closing, "")
    return f"<{tag}>\n{text}\n{closing}"


def build_explain_messages(question):
    return [{"role": "user", "content": wrap("student_question", question)}]
