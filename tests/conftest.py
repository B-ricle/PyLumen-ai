import shutil
import subprocess

import pytest

import logger
from services import retry_controller, sandbox


def docker_running():
    if shutil.which("docker") is None:
        return False
    try:
        return subprocess.run(["docker", "info"], capture_output=True, timeout=10).returncode == 0
    except (subprocess.TimeoutExpired, OSError):
        return False


def pytest_configure(config):
    config.addinivalue_line("markers", "docker: needs a running Docker daemon (skipped otherwise)")


def pytest_collection_modifyitems(config, items):
    if not docker_running():
        skip = pytest.mark.skip(reason="Docker is not running")
        for item in items:
            if "docker" in item.keywords:
                item.add_marker(skip)


@pytest.fixture(autouse=True)
def isolate(tmp_path, monkeypatch, request):
    """Keep tests from writing to the real log, waiting between retries, or
    using Docker (unless the test is marked @pytest.mark.docker)."""
    monkeypatch.setattr(logger, "LOG_PATH", tmp_path / "attempts.jsonl")
    monkeypatch.setattr(retry_controller.time, "sleep", lambda seconds: None)
    if request.node.get_closest_marker("docker") is None:
        monkeypatch.setattr(sandbox, "available", lambda: False)
