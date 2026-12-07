# PyLumen-ai
An LLM-powered Python tutoring system designed to teach programming fundamentals through interactive explanations, code generation, debugging, adaptive feedback, and sandboxed coding exercises.

## Modes

- **Explain**: explains a Python concept, with an example and a common mistake.
- **Examples**: a worked, runnable example with a walkthrough.
- **Debug**: finds the bug in the student's code and guides the fix without rewriting it.
- **Exercises**: pick one of 12 ready-made practice problems (free: no API call), or ask the tutor for a new one. A generated exercise's answer key comes from running a hidden reference solution in a Docker sandbox; the ready-made ones were verified the same way (`tests/test_problem_bank.py`). **Check Answer** runs the student's code in the same sandbox, spots "printed instead of returned", and offers **Explain my result**, a two-line explanation of why it failed while the checker's grade stays final.
- **Feedback**: marks a student's solution to an assignment.

Topics: introductory Python (variables, conditionals, loops, functions, lists) and intermediate data structures (arrays, stacks, queues, linked lists, hash tables, trees, graphs).

## Run it locally

1. Install Python 3.10+ and [Docker Desktop](https://www.docker.com/products/docker-desktop/), and start Docker Desktop. Without Docker, everything works except automatic checking of answers.
2. Create a `.env` file in this folder (it is git-ignored):
   ```
   ANTHROPIC_API_KEY=your-key-here
   ```
3. Install and start:
   ```bash
   pip install -r requirements.txt
   docker pull python:3.12-slim
   streamlit run app.py
   ```

## Tests and evaluation

```bash
python -m pytest
python -m evaluation.run_eval --run-id final
python -m evaluation.run_eval --cases extension_cases.json --run-id ext
```

The evaluation writes a metrics table and a scoring sheet to `evaluation/results/`. Tests that need Docker are skipped if it isn't running.

## Deploy

See [deploy/DEPLOY.md](deploy/DEPLOY.md) for AWS Lightsail.
