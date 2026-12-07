"""The only module that writes the attempt log.

One JSON object per line in logs/attempts.jsonl (git-ignored). Never log
student text, prompts, responses, or anything from .env.
"""

import json
import threading
from datetime import datetime, timezone
from pathlib import Path

LOG_PATH = Path(__file__).resolve().parent / "logs" / "attempts.jsonl"

# Streamlit runs each browser session in its own thread; the lock stops two
# sessions from writing half-lines into each other.
_lock = threading.Lock()


def write(record):
    line = {"ts": datetime.now(timezone.utc).isoformat(timespec="seconds"), **record}
    with _lock:
        LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
        with LOG_PATH.open("a", encoding="utf-8") as f:
            f.write(json.dumps(line) + "\n")
