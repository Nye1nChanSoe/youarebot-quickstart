import os
import sys
from pathlib import Path
from uuid import uuid4

import requests
import streamlit as st

# So Streamlit can import from the app package
sys.path.append(str(Path(__file__).resolve().parents[2]))

from app.models import GetMessageRequestModel


DEFAULT_BOT_URL = os.getenv("BOT_URL", "http://localhost:6872")


st.set_page_config(initial_sidebar_state="collapsed")

st.markdown("# LLM Chat 🚀")
st.sidebar.markdown("# LLM Chat 🚀")


# One dialog id for one chat session
if "dialog_id" not in st.session_state:
    st.session_state.dialog_id = str(uuid4())

# Store chat messages in Streamlit state
if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": "Type something",
        }
    ]

# Simple running metric for this assignment
if "total_messages" not in st.session_state:
    st.session_state.total_messages = 0


with st.sidebar:
    if st.button("Reset"):
        st.session_state.messages = [
            {
                "role": "assistant",
                "content": "Type something",
            }
        ]
        st.session_state.dialog_id = str(uuid4())
        st.session_state.total_messages = 0
        st.rerun()

    bot_url = st.text_input(
        "Bot url",
        value=DEFAULT_BOT_URL,
        disabled=True,
    )

    st.text_input(
        "Dialog id",
        value=st.session_state.dialog_id,
        disabled=True,
    )

    st.markdown("### Metrics")
    st.write(f"Total messages: {st.session_state.total_messages}")


# Render previous messages
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])


if message := st.chat_input():
    # Save and show user message
    st.session_state.messages.append(
        {
            "role": "user",
            "content": message,
        }
    )
    st.session_state.total_messages += 1

    # Send user message to FastAPI bot backend
    response = requests.post(
        f"{bot_url}/get_message",
        json=GetMessageRequestModel(
            dialog_id=st.session_state.dialog_id,
            last_msg_text=message,
            last_message_id=uuid4(),
        ).model_dump(mode="json"),
        timeout=120,
    )
    response.raise_for_status()

    assistant_text = response.json()["new_msg_text"]

    # Save LLM response
    st.session_state.messages.append(
        {
            "role": "assistant",
            "content": assistant_text,
        }
    )
    st.session_state.total_messages += 1

    st.rerun()