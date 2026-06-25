import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[2]))

from uuid import uuid4

import requests
import streamlit as st

from app.models import GetMessageRequestModel, IncomingMessage

default_echo_bot_url = "http://localhost:6872"

st.set_page_config(initial_sidebar_state="collapsed")

st.markdown("# Echo bot + Classifier 🚀")
st.sidebar.markdown("# Echo bot + Classifier 🚀")

if "dialog_id" not in st.session_state:
    st.session_state.dialog_id = str(uuid4())

if "messages" not in st.session_state:
    st.session_state["messages"] = [
        {
            "role": "assistant",
            "content": "Type something",
            "probability": None,
        }
    ]

if "total_messages" not in st.session_state:
    st.session_state.total_messages = 0

if "probability_sum" not in st.session_state:
    st.session_state.probability_sum = 0.0


def classify_message(text: str, participant_index: int) -> float:
    payload = IncomingMessage(
        text=text,
        dialog_id=st.session_state.dialog_id,
        id=uuid4(),
        participant_index=participant_index,
    )

    response = requests.post(
        echo_bot_url + "/predict",
        json=payload.model_dump(mode="json"),
        timeout=60,
    )
    response.raise_for_status()

    return float(response.json()["is_bot_probability"])


with st.sidebar:
    if st.button("Reset"):
        st.session_state.pop("messages", None)
        st.session_state.dialog_id = str(uuid4())
        st.session_state.total_messages = 0
        st.session_state.probability_sum = 0.0
        st.rerun()

    echo_bot_url = st.text_input(
        "Bot url",
        key="echo_bot_url",
        value=default_echo_bot_url,
        disabled=True,
    )

    dialog_id = st.text_input("Dialog id", key="dialog_id", disabled=True)

    if st.session_state.total_messages > 0:
        avg_probability = (
            st.session_state.probability_sum / st.session_state.total_messages
        )
    else:
        avg_probability = 0.0

    st.markdown("### Metrics")
    st.write(f"Total classified messages: {st.session_state.total_messages}")
    st.write(f"Average bot probability: `{avg_probability:.3f}`")


for msg in st.session_state["messages"]:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])

        if msg.get("probability") is not None:
            st.caption(f"Bot probability: {msg['probability']:.3f}")


if message := st.chat_input():
    user_probability = classify_message(message, participant_index=0)

    user_msg = {
        "role": "user",
        "content": message,
        "probability": user_probability,
    }

    st.session_state["messages"].append(user_msg)
    st.session_state.total_messages += 1
    st.session_state.probability_sum += user_probability

    response = requests.post(
        echo_bot_url + "/get_message",
        json=GetMessageRequestModel(
            dialog_id=dialog_id,
            last_msg_text=message,
            last_message_id=uuid4(),
        ).model_dump(mode="json"),
        timeout=60,
    )

    json_response = response.json()
    assistant_text = json_response["new_msg_text"]

    assistant_probability = classify_message(assistant_text, participant_index=1)

    assistant_msg = {
        "role": "assistant",
        "content": assistant_text,
        "probability": assistant_probability,
    }

    st.session_state["messages"].append(assistant_msg)
    st.session_state.total_messages += 1
    st.session_state.probability_sum += assistant_probability

    st.rerun()