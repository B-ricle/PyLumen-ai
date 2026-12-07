import pytest

import logger
from services import retry_controller


@pytest.fixture(autouse=True)
def isolate(tmp_path, monkeypatch):
    """Keep tests from writing to the real log or waiting between retries."""
    monkeypatch.setattr(logger, "LOG_PATH", tmp_path / "attempts.jsonl")
    monkeypatch.setattr(retry_controller.time, "sleep", lambda seconds: None)
