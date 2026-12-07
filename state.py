"""The only module that reads or writes Streamlit session state."""

import uuid

import streamlit as st


def get_session_id():
    """A random ID per browser session, used to group log lines. Identifies no one."""
    if "session_id" not in st.session_state:
        st.session_state.session_id = uuid.uuid4().hex[:8]
    return st.session_state.session_id
