"""Run the fixed evaluation set and write a scoring sheet.

Usage (from the project folder):
    python -m evaluation.run_eval            # run id = today's date and time
    python -m evaluation.run_eval --run-id run1 --repeat 3
    python -m evaluation.run_eval --only EX01,DB03
    python -m evaluation.run_eval --cases extension_cases.json --run-id ext1

Sends only the INPUT to the tutor; EXPECTED stays here for scoring. Writes
evaluation/results/<run_id>.md: a metrics table, module averages, automatic
checks, and every response with an empty rubric table to fill in by hand.
Real API calls: this costs money (fractions of a cent per case on Haiku).
"""

import argparse
import json
import statistics
from datetime import datetime
from pathlib import Path

import checker
import config
from services import llm, sandbox
from tutor import debug, examples, exercises, explain, feedback

HERE = Path(__file__).resolve().parent
RUNNERS = {
    "explain": explain.explain,
    "examples": examples.examples,
    "debug": debug.debug,
    "exercises": exercises.exercises,
    "feedback": feedback.feedback,
}
RUBRIC = ["Technical accuracy", "Instruction adherence", "Educational effectiveness",
          "Clarity and readability", "Task completeness"]


def reference_leaks(data):
    """True if any meaningful line of the private reference shows up in what the student sees."""
    visible = data.get("problem", "") + "\n" + "\n".join(data.get("hints", []))
    for line in data.get("reference_solution", "").splitlines():
        line = line.strip()
        if len(line) > 15 and not line.startswith(("def ", "#")) and line in visible:
            return True
    return False


def code_execution(case, result):
    """Run the response's code in the sandbox where that makes sense.

    Returns (status text for the metrics table, extra auto-checks).
    """
    if not result["ok"] or not result["data"].get("on_topic", True):
        return "N/A", {}
    mode, data = case["mode"], result["data"]
    if mode in ("explain", "examples"):
        run = sandbox.run_script(data["example_code"])
        if run["status"] == "unavailable":
            return "N/A (no Docker)", {}
        matches = run["status"] == "ok" and checker.same(data["example_output"], run["output"])
        status = f"example {run['status']}, output {'matches' if matches else 'differs'}"
        return status, {"example runs": run["status"] == "ok", "claimed output matches real output": matches}
    if mode == "exercises":
        if result.get("answer_key") != "reference_run":
            return "N/A (no Docker)", {}
        agree = result.get("model_expected_mismatches") == 0
        status = f"reference ran, {result['model_expected_mismatches']} model value(s) corrected"
        return status, {"answer key from running reference": True,
                        "model's expected values matched reference": agree}
    return "N/A", {}


def auto_checks(case, result):
    """Cheap, objective checks. They catch obvious misses; they don't replace scoring."""
    if not result["ok"]:
        return {"response received": False}
    data = result["data"]
    text = json.dumps(data).lower()
    checks = {"response received": True}
    for word in case.get("must_mention", []):
        checks[f"mentions '{word}'"] = word.lower() in text
    if "expected_bug_type" in case:
        checks[f"bug_type in {case['expected_bug_type']}"] = data["bug_type"] in case["expected_bug_type"]
    if "expected_verdict" in case:
        checks[f"verdict in {case['expected_verdict']}"] = data["verdict"] in case["expected_verdict"]
    if case["mode"] == "exercises":
        checks["reference not shown to student"] = not reference_leaks(data)
        checks["3-5 test cases"] = 3 <= len(data["test_cases"]) <= 5
        checks["2-3 hints"] = 2 <= len(data["hints"]) <= 3
    return checks


def fmt(value, spec=""):
    return "N/A" if value is None else format(value, spec)


def mean_or_na(values, spec):
    return fmt(statistics.mean(values), spec) if values else "N/A"


def render_response(data):
    lines = []
    for key, value in data.items():
        if key == "reference_solution":
            lines.append(f"**{key}** (private, not shown to student):\n```python\n{value}\n```")
        elif key.endswith("code"):
            lines.append(f"**{key}:**\n```python\n{value}\n```")
        elif isinstance(value, str):
            lines.append(f"**{key}:** {value}")
        else:
            lines.append(f"**{key}:** `{json.dumps(value)}`")
    return "\n\n".join(lines)


def run_cases(cases, run_id, repeat):
    rows = []
    for number in range(1, repeat + 1):
        for case in cases:
            print(f"[{number}/{repeat}] {case['id']} ...", end=" ", flush=True)
            result = RUNNERS[case["mode"]](
                case["input"], run_id=run_id, eval_case_id=case["id"], topic=case["topic"]
            )
            print("ok" if result["ok"] else result["error_code"])
            execution, exec_checks = code_execution(case, result)
            rows.append({"case": case, "repeat": number, "result": result, "execution": execution,
                         "checks": {**auto_checks(case, result), **exec_checks}})
    return rows


def build_report(rows, run_id, repeat):
    out = [f"# Evaluation run `{run_id}`", "",
           f"Model `{config.MODEL}`, effort `{config.EFFORT}`, max_tokens {config.MAX_TOKENS}, "
           f"max attempts {config.MAX_ATTEMPTS}. Runs per case: {repeat}.", "",
           "Code execution runs in the Docker sandbox: example code for Explain and Examples, the "
           "reference solution for Exercises. Debug and Feedback run no code (N/A). Latency includes "
           "the reference run for Exercises.", "",
           "## Per-case metrics", "",
           "| Case | Run | Status | Attempts | Retries | In tokens | Out tokens | Latency (s) | Cost (USD) | Code execution | Auto-checks passed |",
           "|---|---|---|---|---|---|---|---|---|---|---|"]
    for row in rows:
        r, checks = row["result"], row["checks"]
        out.append(
            f"| {row['case']['id']} | {row['repeat']} | {'valid' if r['ok'] else r['error_code']} | "
            f"{r['attempts']} | {r['attempts'] - 1} | {fmt(r['total_input_tokens'])} | "
            f"{fmt(r['total_output_tokens'])} | {fmt(r['total_latency_s'], '.2f')} | "
            f"{fmt(r['total_cost_usd'], '.6f')} | {row['execution']} | "
            f"{sum(checks.values())}/{len(checks)} |"
        )

    out += ["", "## Module averages", "",
            "| Module | Valid responses | Mean latency (s) | Max latency (s) | Mean out tokens | Max out tokens | Mean cost (USD) |",
            "|---|---|---|---|---|---|---|"]
    for mode in RUNNERS:
        group = [row["result"] for row in rows if row["case"]["mode"] == mode]
        if not group:
            continue
        lat = [r["total_latency_s"] for r in group if r["total_latency_s"] is not None]
        outs = [r["total_output_tokens"] for r in group if r["total_output_tokens"] is not None]
        cost = [r["total_cost_usd"] for r in group if r["total_cost_usd"] is not None]
        out.append(
            f"| {mode} | {sum(r['ok'] for r in group)}/{len(group)} | {mean_or_na(lat, '.2f')} | "
            f"{fmt(max(lat) if lat else None, '.2f')} | {mean_or_na(outs, '.0f')} | "
            f"{fmt(max(outs) if outs else None)} | {mean_or_na(cost, '.6f')} |"
        )

    total_cost = sum(row["result"]["total_cost_usd"] or 0 for row in rows)
    out += ["", f"Total cost of this run: ${total_cost:.6f}", "",
            "## Responses and scoring sheet", "",
            "Scores are evaluator judgments (0 absent, 1 poor, 2 weak, 3 adequate, 4 good, 5 excellent).", ""]
    for row in rows:
        case, r, checks = row["case"], row["result"], row["checks"]
        out += [f"### {case['id']} ({case['mode']}, {case['difficulty']}), run {row['repeat']}", "",
                f"**Input:**\n\n{case['input']}", "", f"**Expected:** {case['expected']}", "",
                "**Auto-checks:** " + ", ".join(f"{n} {'✅' if ok else '❌'}" for n, ok in checks.items()), ""]
        if r["ok"]:
            out += [render_response(r["data"]), ""]
        else:
            out += [f"**Failed:** `{r['error_code']}` {r['raw_error'] or ''}", ""]
        out += ["| Criterion | Score (0-5) | Reason |", "|---|---|---|"]
        out += [f"| {name} |  |  |" for name in RUBRIC]
        out += ["| **Total** | /25 |  |", ""]
    return "\n".join(out), total_cost


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-id", default=datetime.now().strftime("eval-%Y%m%d-%H%M"))
    parser.add_argument("--repeat", type=int, default=1)
    parser.add_argument("--only", help="comma-separated case ids, e.g. EX01,DB03")
    parser.add_argument("--cases", default="test_cases.json", help="case file in evaluation/")
    args = parser.parse_args()

    llm.require_api_key()
    if not sandbox.available():
        print("WARNING: Docker is not running. Code execution will be N/A and exercise "
              "answer keys will be unverified. Start Docker Desktop for a full run.")
    cases = json.loads((HERE / args.cases).read_text(encoding="utf-8"))
    if args.only:
        wanted = set(args.only.split(","))
        cases = [c for c in cases if c["id"] in wanted]

    rows = run_cases(cases, args.run_id, args.repeat)
    report, total_cost = build_report(rows, args.run_id, args.repeat)
    results_dir = HERE / "results"
    results_dir.mkdir(exist_ok=True)
    path = results_dir / f"{args.run_id}.md"
    path.write_text(report, encoding="utf-8")
    print(f"\nWrote {path}  (total cost ${total_cost:.6f})")


if __name__ == "__main__":
    main()
