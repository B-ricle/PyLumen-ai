import hmac
import uuid

import streamlit as st

import config
import problem_bank
import state
from services import llm
from tutor import debug, examples, exercises, explain, feedback

try:
    # A code editor with line numbers, syntax colours and Tab to indent.
    from streamlit_ace import st_ace
except ImportError:
    st_ace = None  # falls back to a plain text box

st.set_page_config(
    page_title="PyLumen",
    page_icon="💡",
    layout="wide"
)

try:
    llm.require_api_key()
except RuntimeError as error:
    st.error(str(error))
    st.stop()

# On a public server, stop strangers from spending the API credit.
if config.REQUIRE_PASSWORD and not config.APP_PASSWORD:
    st.error("This server requires APP_PASSWORD to be set in .env.")
    st.stop()
if config.APP_PASSWORD and not state.is_unlocked():
    st.title("PyLumen")
    password = st.text_input("Password", type="password")
    if password and hmac.compare_digest(password, config.APP_PASSWORD):
        state.unlock()
        st.rerun()
    elif password:
        st.error("Wrong password.")
    st.stop()

# What the student sees for each error code. Never show raw API errors.
FRIENDLY_ERRORS = {
    "timeout": "The tutor took too long to answer.",
    "connection_error": "Couldn't reach the tutor. Check your internet connection.",
    "rate_limit": "The tutor is busy right now.",
    "server_error": "The tutor service is having trouble.",
    "truncated": "The answer was too long to finish. Try asking about one idea at a time.",
    "refusal": "The tutor couldn't answer that. Try rephrasing it.",
    "empty_field": "The tutor's answer came back incomplete.",
    "reference_failed": "The tutor couldn't build a working exercise.",
}
SETUP_PROBLEM = "PyLumen isn't set up correctly. Please tell your instructor."


def show_error(result):
    message = FRIENDLY_ERRORS.get(result["error_code"], SETUP_PROBLEM)
    if result["retryable"]:
        message += " Click Submit to try again."
    st.error(message)


def section(title, text):
    st.subheader(title)
    st.markdown(text)


def show_explain(data):
    section("In short", data["summary"])
    section("Explanation", data["explanation"])
    st.subheader("Example")
    st.code(data["example_code"], language="python")
    st.caption("Output")
    st.code(data["example_output"], language="text")
    section("Common mistake", data["common_mistake"])


def show_examples(data):
    st.markdown(data["summary"])
    st.subheader("Example")
    st.code(data["example_code"], language="python")
    st.caption("Output")
    st.code(data["example_output"], language="text")
    section("How it works", data["walkthrough"])
    section("Assumptions", data["assumptions"])
    section("Try this next", data["try_next"])


BUG_LABELS = {
    "syntax_error": "Syntax error: Python can't run the code",
    "runtime_error": "Runtime error: the code stops partway",
    "logic_error": "Logic error: the code runs but gives the wrong result",
    "none": "No bug found",
    "not_enough_information": "Not enough information",
}


def show_debug(data):
    st.markdown(data["summary"])
    st.info(BUG_LABELS[data["bug_type"]])
    section("Where", data["where"])
    section("What happens", data["what_happens"])
    section("Why", data["why"])
    section("How to fix it", data["how_to_fix"])
    section("Check your fix", data["check_your_fix"])


VERDICT_LABELS = {
    "correct": ("✅ Correct", st.success),
    "partially_correct": ("🟡 Partly correct", st.warning),
    "incorrect": ("❌ Not correct yet", st.error),
}


def show_feedback(data):
    label, box = VERDICT_LABELS[data["verdict"]]
    box(label)
    st.markdown(data["summary"])
    section("What you did well", data["strengths"])
    section("Issues", data["issues"])
    case = data["failing_case"]
    if case["input"].strip().lower() != "none":
        st.subheader("A case that fails")
        st.markdown(f"- **Input:** `{case['input']}`\n- **Expected:** `{case['expected']}`\n"
                    f"- **Your code gives:** `{case['actual']}`")
    section("Suggestion", data["suggestion"])
    section("Concept to review", data["concept_to_review"])


def public_exercise(result):
    """The parts of an exercise the student may see. Leaves out the reference solution."""
    data = result["data"]
    return {
        "id": uuid.uuid4().hex[:8],
        "title": data["title"],
        "concepts": data["concepts"],
        "problem": data["problem"],
        "function_signature": data["function_signature"],
        "test_cases": [{"call": c["call"], "expected": c["expected"]} for c in data["test_cases"]],
        "hints": data["hints"],
        "answer_key": result.get("answer_key"),
    }


GRADE_MESSAGES = {
    "correct": (st.success, "🎉 All tests passed!"),
    "incorrect": (st.warning, "Some tests don't pass yet. Compare your results with the expected ones below."),
    "code_error": (st.error, "Your code raised an error. Read the message below; it says what went wrong."),
    "code_timeout": (st.error, f"Your code ran for more than {config.SANDBOX_TIMEOUT_SECONDS} seconds. "
                               "Check for a loop that never ends."),
    "code_memory": (st.error, "Your code used too much memory. Check for a list that grows forever."),
    "sandbox_slow": (st.warning, "The code checker took too long to start (Docker can be slow the first "
                                 "time). Click Check Answer again."),
    "unavailable": (st.info, "Automatic checking isn't available right now."),
}


def show_grade(graded):
    box, message = GRADE_MESSAGES[graded["result"]]
    if graded["result"] in ("sandbox_slow", "unavailable"):
        box(message)  # the code never ran, so there are no test results to show
        return
    passed = sum(t["passed"] for t in graded["tests"])
    box(f"{message} ({passed}/{len(graded['tests'])} tests passed)")
    if graded.get("hint"):
        st.info(graded["hint"])
    if graded["load_error"]:
        st.code(graded["load_error"], language="text")
    for test in graded["tests"]:
        mark = "✅" if test["passed"] else "❌"
        st.markdown(f"{mark} `{test['call']}`: expected `{test['expected']}`, got `{test['actual']}`")


def show_result_explanation(data):
    """Feedback mode's explanation of a failed check. Its verdict is not shown:
    the checker has already decided, and the tutor only explains why."""
    st.subheader("Why it doesn't pass yet")
    st.markdown(data["summary"])
    section("What's going wrong", data["issues"])
    section("What to try", data["suggestion"])
    section("What you did well", data["strengths"])
    section("Concept to review", data["concept_to_review"])


def code_editor(starter, key):
    if st_ace is not None:
        st.caption("Write your function here, then click Check Answer. Tab indents.")
        return st_ace(value=starter, language="python", theme="tomorrow_night", key=key,
                      height=260, font_size=14, tab_size=4, auto_update=True) or ""
    return st.text_area("Write your function here, then click Check Answer.", value=starter,
                        key=key, height=260, max_chars=5000)


def show_exercise(exercise):
    st.subheader(exercise["title"])
    st.caption("Concepts: " + ", ".join(exercise["concepts"]))
    st.markdown(exercise["problem"])
    st.code(exercise["function_signature"], language="python")
    st.subheader("Test cases")
    for case in exercise["test_cases"]:
        st.code(f"{case['call']}  # should return {case['expected']}", language="python")
    st.subheader("Hints")
    for number, hint in enumerate(exercise["hints"], start=1):
        with st.expander(f"Hint {number}"):
            st.markdown(hint)

    st.subheader("Your solution")
    # Start from the signature, so the def line and indentation are already right.
    starter = f"{exercise['function_signature']}\n    # Write your code here\n    pass\n"
    code = code_editor(starter, key=f"solution-{exercise['id']}")
    if st.button("Check Answer"):
        if exercise["answer_key"] != "reference_run":
            st.info("Automatic checking isn't available right now (the code sandbox isn't running).")
            return
        if not code.strip() or code.strip() == starter.strip():
            st.warning("Write your solution first.")
            return
        if len(code) > 5000:
            st.warning("Your solution is too long (over 5,000 characters).")
            return
        with st.spinner("Running your code safely..."):
            graded = exercises.check_answer(exercise, code, session_id=state.get_session_id())
        state.set_check({**graded, "code": code})

    check = state.get_check()
    if not check:
        return
    graded = check["graded"]
    show_grade(graded)
    if graded["result"] in ("incorrect", "code_error", "code_timeout", "code_memory"):
        if check["explanation"] is None and st.button("Explain my result"):
            with st.spinner("Thinking..."):
                result = exercises.explain_result(exercise, graded["code"], graded,
                                                  session_id=state.get_session_id())
            state.set_check(graded, explanation=result)
            check = state.get_check()
        explanation = check["explanation"]
        if explanation is not None:
            if explanation["ok"] and explanation["data"].get("on_topic", True):
                show_result_explanation(explanation["data"])
            else:
                st.error("The tutor couldn't explain this result right now.")


def show_problem_picker():
    """Ready-made problems: students can see what is available, and they cost no API credit."""
    problems = problem_bank.load()
    topics = problem_bank.topics()
    level_of = {p["topic"]: p["level"] for p in problems}
    topic = st.selectbox("Topic", topics, format_func=lambda t: f"{t}  ({level_of[t]})")
    choices = [p for p in problems if p["topic"] == topic]
    problem = st.selectbox("Problem", choices, format_func=lambda p: p["title"])
    if st.button("Start this problem"):
        state.set_exercise(problem)


MODES = {
    "Explain": (explain.explain, show_explain, "What would you like to learn?"),
    "Examples": (examples.examples, show_examples, "What would you like to see an example of?"),
    "Debug": (debug.debug, show_debug, "Paste your code and describe what's going wrong."),
    "Exercises": (exercises.exercises, None, "Describe the exercise you'd like (for example: loops over a list)."),
    "Feedback": (feedback.feedback, show_feedback, "Paste the assignment and your code."),
}

st.title("PyLumen")
st.caption("Illuminating the path to programming.")

mode = st.sidebar.radio("Tutoring Assistance", list(MODES))
run, show, prompt_label = MODES[mode]

st.header(mode)

PICK, ASK = "Pick a practice problem", "Ask the tutor for a new exercise"
source = None
if mode == "Exercises":
    source = st.radio("How would you like to start?", [PICK, ASK], horizontal=True,
                      help="Practice problems are ready-made and free. A new exercise is written by the tutor "
                           "for whatever you ask, and uses API credit.")
    if source == PICK:
        show_problem_picker()

if source != PICK:
    user_input = st.text_area(prompt_label, max_chars=config.MAX_QUESTION_CHARS, height=150)
    if st.button("Submit"):
        if not user_input.strip():
            st.warning("Please enter a message.")
        else:
            with st.spinner("Thinking..."):
                result = run(user_input, session_id=state.get_session_id())
            if not result["ok"]:
                show_error(result)
            elif not result["data"].get("on_topic", True):
                st.info(result["data"]["summary"])
            elif mode == "Exercises":
                # Generated once and kept in session state; Check Answer never regenerates it.
                state.set_exercise(public_exercise(result))
            else:
                show(result["data"])

# The exercise is drawn from session state, so it stays on screen across clicks.
if mode == "Exercises" and state.get_exercise():
    show_exercise(state.get_exercise())
