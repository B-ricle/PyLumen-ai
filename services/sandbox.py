"""Runs untrusted Python in a locked-down Docker container.

Used for student answers (Check Answer), reference solutions, and example
code. The container gets no network, no API key, no .env, no project files,
a read-only filesystem, a non-root user, and limits on time, memory,
processes and output. Code goes in through stdin, so nothing is written to
the host.
"""

import json
import shutil
import subprocess
import time
import uuid

import config

# Extra seconds for the container itself to start, on top of the code's own limit.
STARTUP_ALLOWANCE_SECONDS = 25


def _docker_command(name):
    limit = config.SANDBOX_TIMEOUT_SECONDS
    out_limit = config.SANDBOX_OUTPUT_LIMIT_BYTES
    # Output goes to a small in-memory /tmp first (so a print loop can't flood
    # the host), then only the first out_limit bytes are sent back. The exit
    # code of python is kept (124 or 137 = stopped by the time limit).
    inner = (
        f"timeout -s KILL {limit} python -I - > /tmp/out 2>&1; code=$?; "
        f"head -c {out_limit} /tmp/out; exit $code"
    )
    return [
        "docker", "run", "--rm", "-i",
        "--pull", "never",  # a missing image fails at once instead of downloading mid-check
        "--name", name,
        "--network", "none",
        "--memory", config.SANDBOX_MEMORY,
        "--memory-swap", config.SANDBOX_MEMORY,
        "--cpus", "0.5",
        "--pids-limit", "64",
        "--read-only",
        "--tmpfs", "/tmp:rw,size=16m",
        "--user", "65534:65534",
        "--cap-drop", "ALL",
        "--security-opt", "no-new-privileges",
        config.SANDBOX_IMAGE,
        "sh", "-c", inner,
    ]


def available():
    """True if Docker is installed, its daemon answers, and the sandbox image is downloaded."""
    if shutil.which("docker") is None:
        return False
    try:
        for command in (["docker", "info"], ["docker", "image", "inspect", config.SANDBOX_IMAGE]):
            if subprocess.run(command, capture_output=True, timeout=10).returncode != 0:
                return False
        return True
    except (subprocess.TimeoutExpired, OSError):
        return False


def run_script(script):
    """Run a Python script in the sandbox.

    Returns {"status", "output", "exit_code", "latency_s"} where status is
    "ok", "error" (non-zero exit), "timeout" (the code ran too long),
    "memory" (used too much memory), "slow_start" (the container itself did
    not finish in time, so the code may never have run), or "unavailable"
    (Docker not running or the image not downloaded).
    """
    if not available():
        return {"status": "unavailable", "output": "", "exit_code": None, "latency_s": None}

    name = f"pylumen-{uuid.uuid4().hex[:12]}"
    start = time.monotonic()
    try:
        proc = subprocess.run(
            _docker_command(name),
            input=script.encode("utf-8"),
            capture_output=True,
            timeout=config.SANDBOX_TIMEOUT_SECONDS + STARTUP_ALLOWANCE_SECONDS,
        )
    except subprocess.TimeoutExpired:
        # The code's own limit is enforced inside the container, so reaching
        # this outer limit means Docker was slow, not that the code looped.
        # Killing the docker client does not stop the container, so stop it by name.
        subprocess.run(["docker", "kill", name], capture_output=True)
        return {"status": "slow_start", "output": "", "exit_code": None,
                "latency_s": time.monotonic() - start}

    latency = time.monotonic() - start
    output = proc.stdout.decode("utf-8", errors="replace")
    code = proc.returncode
    if code == 0:
        status = "ok"
    elif "MemoryError" in output:
        status = "memory"
    elif code in (124, 137):
        # Our time limit kills with SIGKILL (137). An out-of-memory kill is
        # also 137 but happens early, so use the elapsed time to tell them apart.
        status = "timeout" if latency >= config.SANDBOX_TIMEOUT_SECONDS else "memory"
    else:
        status = "error"
    return {"status": status, "output": output, "exit_code": code, "latency_s": latency}


_HARNESS = '''
import json as _json
_marker = __MARKER__
_calls = _json.loads(__CALLS__)
_ns = {"__name__": "__student__"}
try:
    exec(compile(__CODE__, "<your code>", "exec"), _ns)
except BaseException as _e:
    print(_marker + _json.dumps({"load_error": type(_e).__name__ + ": " + str(_e)}), flush=True)
    raise SystemExit(0)
for _i, _call in enumerate(_calls):
    try:
        _value = eval(_call, _ns)
        print(_marker + _json.dumps({"i": _i, "repr": repr(_value)}), flush=True)
    except BaseException as _e:
        print(_marker + _json.dumps({"i": _i, "error": type(_e).__name__ + ": " + str(_e)}), flush=True)
'''


def run_tests(code, calls):
    """Run `code`, then evaluate each call (e.g. "total([1, 2])") and capture repr(result).

    Returns {"status", "load_error", "results", "output", "latency_s"}.
    `results` has one entry per call: {"repr": ...}, {"error": ...}, or None if
    the run stopped before reaching it.
    """
    marker = f"@@PYLUMEN-{uuid.uuid4().hex}@@"
    script = (
        _HARNESS.replace("__MARKER__", repr(marker))
        .replace("__CALLS__", repr(json.dumps(calls)))
        .replace("__CODE__", repr(code))
    )
    run = run_script(script)
    results = [None] * len(calls)
    load_error = None
    student_output = []
    for line in run["output"].splitlines():
        if line.startswith(marker):
            try:
                item = json.loads(line[len(marker):])
            except json.JSONDecodeError:
                continue
            if "load_error" in item:
                load_error = item["load_error"]
            elif 0 <= item.get("i", -1) < len(calls):
                results[item["i"]] = {k: v for k, v in item.items() if k != "i"}
        else:
            student_output.append(line)
    return {
        "status": run["status"],
        "load_error": load_error,
        "results": results,
        "output": "\n".join(student_output),
        "latency_s": run["latency_s"],
    }
