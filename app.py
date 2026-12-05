import streamlit as st

st.set_page_config(
    page_title="PyLumen",
    layout="wide"
)

st.title("PyLumen")
st.caption("Illuminating the path to programming.")

mode = st.sidebar.radio(
    "Tutoring Assistance",
    ["Explain", "Examples","Debug", "Exercises", "Feedback"]
)

st.header(mode)

user_input = st.text_area(
    "What would you like to learn?"
)

if st.button("Submit"):
    if user_input.strip():
        st.write(user_input)
    else:
        st.warning("Please enter a message.")