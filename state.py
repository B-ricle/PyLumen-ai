"""The only module that reads or writes Streamlit session state.

Session state survives Streamlit's reruns (every click reruns the whole
script), so the current exercise is still there when the student clicks
Check Answer.
"""

import uuid

import streamlit as st


def get_session_id():
    """A random ID per browser session, used to group log lines. Identifies no one."""
    if "session_id" not in st.session_state:
        st.session_state.session_id = uuid.uuid4().hex[:8]
    return st.session_state.session_id


def set_exercise(exercise):
    """Store the active exercise. Must not contain the reference solution."""
    if "reference_solution" in exercise:
        raise ValueError("The reference solution must never be stored in session state.")
    st.session_state.exercise = exercise
    clear_check()  # an old result doesn't belong to a new exercise


def get_exercise():
    return st.session_state.get("exercise")


def set_check(graded, explanation=None):
    """The latest Check Answer result (and its explanation), so it survives reruns."""
    st.session_state.check = {"graded": graded, "explanation": explanation}


def get_check():
    return st.session_state.get("check")


def clear_check():
    st.session_state.pop("check", None)


def is_unlocked():
    return st.session_state.get("unlocked", False)


def unlock():
    st.session_state.unlocked = True
