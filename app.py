import uuid

import streamlit as st

from brain import get_reply
from database import init_db, save_chat

st.set_page_config(page_title="ShopEasy Support", page_icon="🛒")
init_db()

WELCOME = (
    "Hi! 👋 I'm ShopEasy's support assistant. I can help with orders, returns, "
    "refunds, shipping, payments and your account. How can I help you today?"
)


def new_chat():
    st.session_state.session_id = str(uuid.uuid4())
    st.session_state.messages = [{"role": "assistant", "content": WELCOME, "ticket_id": None}]


def show_message(message):
    with st.chat_message(message["role"]):
        st.write(message["content"])
        if message.get("ticket_id"):
            st.info(f"🎫 Ticket #{message['ticket_id']} created. Our team will follow up.")


# Session state keeps the conversation alive between reruns
if "messages" not in st.session_state:
    new_chat()

# ---------- Sidebar ----------
with st.sidebar:
    st.header("Try the demo")
    st.markdown("**Ask things like:**")
    st.markdown(
        "- What is your return policy?\n"
        "- How long does delivery take?\n"
        "- Is COD available?\n"
        "- I want to talk to a human"
    )
    st.markdown("**Track a sample order:**")
    st.code("ORD1001  Delivered\nORD1002  Shipped\nORD1003  Out for Delivery\nORD1004  Processing\nORD1005  Cancelled")
    if st.button("🔄 New chat"):
        new_chat()
        st.rerun()
    st.caption("Demo project with fake orders and a fictional store.")

# ---------- Main chat ----------
st.title("🛒 ShopEasy Support")
st.caption("FAQ answers, order tracking and human escalation. No paid AI needed.")

for message in st.session_state.messages:
    show_message(message)

prompt = st.chat_input("Type your question here...")

if prompt:
    session_id = st.session_state.session_id

    user_message = {"role": "user", "content": prompt, "ticket_id": None}
    st.session_state.messages.append(user_message)
    show_message(user_message)
    save_chat(session_id, "user", prompt)

    try:
        result = get_reply(prompt)
    except Exception as error:
        print("get_reply failed:", error)
        result = {
            "reply": "Sorry, something went wrong on our side. Please try again or email support@shopeasy.example.",
            "ticket_id": None,
        }

    bot_message = {"role": "assistant", "content": result["reply"], "ticket_id": result.get("ticket_id")}
    st.session_state.messages.append(bot_message)
    show_message(bot_message)
    save_chat(session_id, "bot", result["reply"])