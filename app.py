# app.py
# Author: Ashley Marte

import streamlit as st

from agent import SupportChatbot
from database import (
    all_facilities,
    approve_request,
    create_tables,
    facility_ids,
    reject_request,
    status_report,
    update_facility_status,
    waiting_requests,
)
from fallback_model import FallbackModel
from keyword_model import KeywordModel
from ollama_model import OllamaModel
from settings import DB_FILE, INSTRUCTIONS, MODEL_NAME
from tools import ReadeTools

ASSISTANT_NAME = "Reade"  # change to the name from main.py

COURSE_MODEL = "Course model, keyword rules if it is down"
KEYWORDS_ONLY = "Keyword rules only (no AI)"


def make_model(choice):
    """Return the model the sidebar asks for."""
    if choice == KEYWORDS_ONLY:
        return KeywordModel()
    return FallbackModel(OllamaModel(MODEL_NAME), KeywordModel())


def show(text):
    """Write text in the page. A $ is escaped so Streamlit does not read it as math."""
    st.markdown(text.replace("$", "\\$"))


create_tables(DB_FILE)
st.title("Reade Intelligence")
choice = st.sidebar.radio("Model", [COURSE_MODEL, KEYWORDS_ONLY])
st.sidebar.caption(
    "If Ollama is not running, the keyword rules answer instead. "
    "They can look things up but cannot file a change request."
)

if "bot" not in st.session_state:
    tools = ReadeTools(DB_FILE)
    st.session_state.bot = SupportChatbot(
        ASSISTANT_NAME, INSTRUCTIONS, tools, KeywordModel()
    )
bot = st.session_state.bot
bot.model = make_model(choice)

chat_tab, staff_tab = st.tabs(["Chat", "Staff"])

with chat_tab:
    for message in bot.history:
        if message["role"] != "tool":
            with st.chat_message(message["role"]):
                show(message["content"])
    user_message = st.chat_input(
        f"Ask {ASSISTANT_NAME} about a facility, a covenant test, or a change request"
    )
    if user_message:
        with st.spinner(f"{ASSISTANT_NAME} is thinking..."):
            bot.respond(user_message)
        st.rerun()

with staff_tab:
    if "notice" in st.session_state:
        st.success(st.session_state.notice)
        del st.session_state.notice

    st.subheader("Waiting for approval")
    waiting = waiting_requests(DB_FILE)
    if waiting == []:
        st.write("Nothing is waiting.")
    for request in waiting:
        number = request["number"]
        text_col, approve_col, reject_col = st.columns([4, 1, 1])
        text_col.text(
            f"Request {number}: {request['facility_id']} to {request['new_value']}"
        )
        if approve_col.button("Approve", key=f"approve{number}"):
            st.session_state.notice = approve_request(DB_FILE, number)
            st.rerun()
        if reject_col.button("Reject", key=f"reject{number}"):
            st.session_state.notice = reject_request(DB_FILE, number)
            st.rerun()

    st.subheader("Facilities")
    st.dataframe(all_facilities(DB_FILE))

    st.subheader("Facilities by status")
    st.dataframe(status_report(DB_FILE))

    st.subheader("Update a facility's status")
    with st.form("update_status"):
        facility_id = st.selectbox("Facility", facility_ids(DB_FILE))
        status = st.selectbox("New status", ["Active", "Watch", "Closed"])
        if st.form_submit_button("Save"):
            update_facility_status(DB_FILE, facility_id, status)
            st.session_state.notice = f"{facility_id} is now {status}."
            st.rerun()
