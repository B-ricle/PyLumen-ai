import streamlit as st

import config
from services import llm
from tutor import explain as explain_tutor

st.set_page_config(
    page_title="PyLumen",
    layout="wide"
)

try:
    llm.require_api_key()
except RuntimeError as error:
    st.error(str(error))
    st.stop()

# What the student sees for each error code. Never show raw API errors.
FRIENDLY_ERRORS = {
    "timeout": "The tutor took too long to answer.",
    "connection_error": "Couldn't reach the tutor. Check your internet connection.",
    "rate_limit": "The tutor is busy right now.",
    "server_error": "The tutor service is having trouble.",
    "truncated": "The answer was too long to finish. Try asking about one idea at a time.",
    "refusal": "The tutor couldn't answer that question. Try rephrasing it.",
    "empty_field": "The tutor's answer came back incomplete.",
}
SETUP_PROBLEM = "PyLumen isn't set up correctly. Please tell your instructor."


def show_error(result):
    message = FRIENDLY_ERRORS.get(result["error_code"], SETUP_PROBLEM)
    if result["retryable"]:
        message += " Click Submit to try again."
    st.error(message)


def show_explanation(data):
    if not data["on_topic"]:
        st.info(data["summary"])
        return
    st.subheader("In short")
    st.markdown(data["summary"])
    st.subheader("Explanation")
    st.markdown(data["explanation"])
    st.subheader("Example")
    st.code(data["example_code"], language="python")
    st.caption("Output")
    st.code(data["example_output"], language="text")
    st.subheader("Common mistake")
    st.markdown(data["common_mistake"])


st.title("PyLumen")
st.caption("Illuminating the path to programming.")

mode = st.sidebar.radio(
    "Tutoring Assistance",
    ["Explain", "Examples", "Debug", "Exercises", "Feedback"]
)

st.header(mode)

user_input = st.text_area(
    "What would you like to learn?",
    max_chars=config.MAX_QUESTION_CHARS,
)

if st.button("Submit"):
    if not user_input.strip():
        st.warning("Please enter a message.")
    elif mode == "Explain":
        with st.spinner("Thinking..."):
            result = explain_tutor.explain(user_input)
        if result["ok"]:
            show_explanation(result["data"])
        else:
            show_error(result)
    else:
        st.info(f"{mode} mode is coming soon.")
