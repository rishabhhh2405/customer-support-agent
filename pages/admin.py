import hmac

import streamlit as st

from database import (
    init_db,
    get_tickets,
    update_ticket_status,
    get_unanswered,
    get_stats,
    get_sessions,
    get_chat_history,
)

st.set_page_config(page_title="Admin - ShopEasy Support", page_icon="🛠️", layout="wide")


def require_password():
    """Show a login box until the correct admin password is entered."""
    if st.session_state.get("admin_ok"):
        return

    try:
        correct = str(st.secrets["ADMIN_PASSWORD"])
    except Exception:
        st.error(
            "Admin password is not set. Add ADMIN_PASSWORD to .streamlit/secrets.toml "
            "(locally) or to the app's Secrets (on Streamlit Cloud)."
        )
        st.stop()

    st.title("🔒 Admin login")
    password = st.text_input("Password", type="password")
    if password:
        if hmac.compare_digest(password.encode(), correct.encode()):
            st.session_state.admin_ok = True
            st.rerun()
        else:
            st.error("Wrong password.")
    st.stop()


require_password()

init_db()

st.title("🛠️ Admin Dashboard")
st.caption("Tickets, unanswered questions and conversations from the support bot.")

# ---------- Top numbers ----------
stats = get_stats()
col1, col2, col3, col4 = st.columns(4)
col1.metric("Conversations", stats["sessions"])
col2.metric("Customer messages", stats["user_messages"])
col3.metric("Open tickets", stats["open_tickets"], f"{stats['high_open']} high priority", delta_color="off")

if stats["user_messages"] > 0:
    answered = max(0, stats["user_messages"] - stats["total_tickets"])
    rate = round(100 * answered / stats["user_messages"])
    col4.metric("Answered by bot", f"{rate}%")
else:
    col4.metric("Answered by bot", "N/A")

tab_tickets, tab_unanswered, tab_chats = st.tabs(
    ["🎫 Tickets", "❓ Unanswered questions", "💬 Conversations"]
)

# ---------- Tickets ----------
with tab_tickets:
    choice = st.selectbox("Show tickets", ["open", "resolved", "all"])
    tickets = get_tickets(None if choice == "all" else choice)

    if not tickets:
        st.info("No tickets here.")

    for ticket in tickets[:50]:
        with st.container(border=True):
            icon = "🔴" if ticket["priority"] == "high" else "🟡"
            st.markdown(f"**{icon} Ticket #{ticket['id']}** · {ticket['priority']} priority · {ticket['created_at']}")
            st.write(f"“{ticket['customer_message']}”")
            st.caption(f"Reason: {ticket['reason']} · Status: {ticket['status']}")

            if ticket["status"] == "open":
                if st.button("✅ Mark resolved", key=f"resolve_{ticket['id']}"):
                    update_ticket_status(ticket["id"], "resolved")
                    st.rerun()
            else:
                if st.button("↩️ Reopen", key=f"reopen_{ticket['id']}"):
                    update_ticket_status(ticket["id"], "open")
                    st.rerun()

# ---------- Unanswered questions ----------
with tab_unanswered:
    st.write(
        "These are messages the bot could not answer. Read them, then add similar "
        "phrasings to `data/faq.json` so the bot learns. This is how real support "
        "bots improve."
    )
    unanswered = get_unanswered()
    if unanswered:
        st.dataframe(
            [{"Time": u["created_at"], "Customer message": u["customer_message"]} for u in unanswered],
            hide_index=True,
        )
    else:
        st.success("Nothing unanswered. 🎉")

# ---------- Conversations ----------
with tab_chats:
    sessions = get_sessions()
    if not sessions:
        st.info("No conversations yet. Chat with the bot first.")
    else:
        labels = {s["session_id"]: f"{s['started']} · {s['messages']} messages" for s in sessions}
        chosen = st.selectbox("Pick a conversation", list(labels), format_func=lambda sid: labels[sid])
        for msg in get_chat_history(chosen):
            role = "user" if msg["role"] == "user" else "assistant"
            with st.chat_message(role):
                st.write(msg["message"])
                st.caption(msg["created_at"])