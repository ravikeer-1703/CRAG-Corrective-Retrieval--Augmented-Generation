"""CRAG Assistant: Streamlit frontend for the FastAPI RAG backend.

Run:     streamlit run app.py
Config:  CRAG_API_URL (default http://127.0.0.1:8000)
Needs:   streamlit>=1.50, requests
"""

import html
import os
import re
import time
from typing import Any

import requests
import streamlit as st

# ---------------------------------------------------------------- Configuration

API_URL = os.getenv("CRAG_API_URL", "http://127.0.0.1:8000").rstrip("/")
AVATARS = {"user": "🧑‍💻", "assistant": "✨"}
SUGGESTIONS = {
    "📄 Summarize": "Give me a summary of the main points in the documents.",
    "🔑 Key terms": "What are the key terms in the documents, and what do they mean?",
    "✅ Action items": "What actions or requirements do the documents mention?",
}
EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
DEFAULT_STATE = {
    "access_token": None,
    "user_name": None,
    "messages": [],
    "pending": None,          # question waiting for an answer
    "conversation_id": None,
    "chat_error": None,
    "previous_chats": None,   # None means "not loaded yet"
    "history_error": None,
    "notice": None,
}
CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Nunito:wght@400;600;800&display=swap');
.stApp {
    background:
        radial-gradient(circle at 0% 0%, #ff9ed2 0, transparent 42%),
        radial-gradient(circle at 100% 0%, #8be9ff 0, transparent 45%),
        radial-gradient(circle at 100% 100%, #ffe66d 0, transparent 45%),
        radial-gradient(circle at 0% 100%, #a8ffcb 0, transparent 45%),
        #fff7ff;
}
.stApp :is(h1, h2, h3, p, label) { font-family: 'Nunito', sans-serif; }
[data-testid="stMain"] :is(h2, h3, p, li, label) { color: #1e0b4b; }
[data-testid="stHeader"] { background: transparent; }
/* Chat column width: change 1200px to taste */
[data-testid="stMainBlockContainer"], [data-testid="stBottomBlockContainer"] {
    max-width: 1200px;
}
.hero {
    background: linear-gradient(120deg, #5b00f5, #d6007f 55%, #e8480c);
    border-radius: 24px; padding: 24px 32px; margin-bottom: 20px;
    box-shadow: 0 12px 30px rgba(214, 0, 127, .35);
}
[data-testid="stMain"] .hero :is(h1, p) { color: #fff; margin: 0; padding: 0; }
[data-testid="stSidebar"] {
    background: linear-gradient(170deg, #2400a8, #7b00d4 55%, #b8006e);
}
[data-testid="stSidebar"] :is(h2, h3, p, label, small) { color: #fff; }
[data-testid="stSidebar"] input { color: #1e0b4b; background: #fff; }
:is(.stButton, .stDownloadButton, .stFormSubmitButton) button {
    border-radius: 999px; border: 0;
    background: linear-gradient(90deg, #6a00f4, #c8006e);
}
:is(.stButton, .stDownloadButton, .stFormSubmitButton) button p {
    color: #fff !important; font-weight: 800;
}
:is(.stButton, .stDownloadButton, .stFormSubmitButton) button:hover {
    filter: brightness(1.15);
}
[data-testid="stSidebar"] :is(.stButton, .stDownloadButton) button {
    background: #ffd60a;
}
[data-testid="stSidebar"] :is(.stButton, .stDownloadButton) button p {
    color: #2b0a57 !important;
}
/* Suggestion buttons: one color each */
[data-testid="stMain"] [data-testid="stColumn"]:nth-of-type(2) button {
    background: linear-gradient(90deg, #0057d9, #007a8a);
}
[data-testid="stMain"] [data-testid="stColumn"]:nth-of-type(3) button {
    background: linear-gradient(90deg, #00794c, #3f7d00);
}
[data-testid="stForm"] {
    background: #fff; border: 3px solid #b026ff; border-radius: 20px;
}
[data-testid="stChatMessage"] {
    background: #fff0f8; border-radius: 18px; padding: 14px 18px;
    border-left: 7px solid #ff1493;
}
[data-testid="stChatMessage"]:has([aria-label="Chat message from user"]) {
    background: #e8f4ff; border-left-color: #0077ff;
}
</style>
"""

# ---------------------------------------------------------------- API client


def api_request(
    method: str,
    path: str,
    *,
    payload: dict[str, Any] | None = None,
    auth: bool = False,
    timeout: int = 30,
) -> tuple[bool, Any]:
    """Call the backend. Returns (True, data) or (False, error message)."""
    token = st.session_state.get("access_token")
    # The backend reads the token from a header literally named "header".
    headers = {"header": token} if auth and token else {}

    try:
        response = requests.request(
            method, f"{API_URL}{path}", json=payload, headers=headers, timeout=timeout
        )
        if auth and response.status_code == 401:
            end_session("Your session expired. Log in again.")
            return False, "Session expired."
        if not response.ok:
            return False, error_message(response)
        return True, response.json() if response.content else {}
    except requests.exceptions.Timeout:
        return False, "The request timed out. Try again."
    except requests.exceptions.ConnectionError:
        return False, "Can't connect to the server. Check that the backend is running."
    except ValueError:
        return False, "The server sent a response that isn't valid JSON."
    except requests.exceptions.RequestException as exc:
        return False, f"Request failed: {exc}"


def error_message(response: requests.Response) -> str:
    fallback = f"Request failed with status {response.status_code}."
    try:
        data = response.json()
    except ValueError:
        return response.text or fallback

    if not isinstance(data, dict):
        return fallback
    detail = data.get("detail") or data.get("error") or data.get("message")
    if isinstance(detail, dict):
        detail = detail.get("message") or detail
    if isinstance(detail, list):  # FastAPI validation errors
        detail = "; ".join(str(item.get("msg", item)) if isinstance(item, dict)
                           else str(item) for item in detail)
    return str(detail or fallback)


@st.cache_data(ttl=15, show_spinner=False)
def check_health() -> dict[str, Any] | None:
    ok, data = api_request("GET", "/health", timeout=5)
    return data if ok and isinstance(data, dict) else None


# ---------------------------------------------------------------- State and actions


def reset_chat() -> None:
    st.session_state.update(
        messages=[], pending=None, conversation_id=None, chat_error=None
    )


def end_session(notice: str | None = None) -> None:
    """Clear all user data. Safe to use as a button callback."""
    st.session_state.update(DEFAULT_STATE | {"messages": [], "notice": notice})


def login(user_name: str, password: str) -> None:
    with st.spinner("Signing you in..."):
        ok, data = api_request(
            "POST", "/login", payload={"user_name": user_name, "password": password}
        )
    if not ok:
        st.error(data)
    elif not isinstance(data, dict) or not data.get("access_token"):
        st.error("Login failed. Check your username and password.")
    else:
        end_session()
        st.session_state.access_token = data["access_token"]
        st.session_state.user_name = user_name
        st.rerun()


def register(details: dict[str, str]) -> None:
    with st.spinner("Creating your account..."):
        ok, data = api_request("POST", "/registration", payload=details)
    if not ok:
        st.error(data)
        return
    login(details["user_name"], details["password"])  # sign in right away


def load_history() -> None:
    ok, data = api_request("GET", "/chat_history", auth=True)
    if ok and isinstance(data, dict):
        st.session_state.previous_chats = data.get("conversations", [])
        st.session_state.history_error = None
    elif st.session_state.access_token:
        st.session_state.previous_chats = []
        st.session_state.history_error = str(data)


def refresh_history() -> None:
    st.session_state.previous_chats = None


def open_conversation(conversation: dict[str, Any]) -> None:
    reset_chat()
    st.session_state.conversation_id = conversation["conversation_id"]
    st.session_state.messages = [
        {"role": m["role"], "content": m["content"]}
        for m in conversation.get("messages", [])
        if m.get("role") in AVATARS
    ]


def remember_conversation() -> None:
    """Move the current chat to the top of the sidebar list."""
    current_id = st.session_state.conversation_id
    if not current_id:
        return
    chats = st.session_state.previous_chats or []
    old = next((c for c in chats if c["conversation_id"] == current_id), {})
    first_question = next(
        (m["content"] for m in st.session_state.messages if m["role"] == "user"),
        "Untitled chat",
    )
    current = {
        "conversation_id": current_id,
        "title": old.get("title") or first_question,
        "messages": list(st.session_state.messages),
    }
    st.session_state.previous_chats = [current] + [
        c for c in chats if c["conversation_id"] != current_id
    ]


def queue_question(question: str) -> None:
    question = question.strip()
    if question and not st.session_state.pending:
        st.session_state.messages.append({"role": "user", "content": question})
        st.session_state.update(pending=question, chat_error=None)


def submit_chat_input() -> None:
    queue_question(st.session_state.chat_box)


def retry_last_question() -> None:
    st.session_state.update(
        pending=st.session_state.messages[-1]["content"], chat_error=None
    )


def extract_answer(data: Any) -> str:
    answer = data.get("chat", "") if isinstance(data, dict) else ""
    if isinstance(answer, list):  # list of content blocks
        answer = "\n".join(
            block.get("text", "") for block in answer if isinstance(block, dict)
        )
    return str(answer or "").strip()


def answer_pending_question() -> None:
    with st.chat_message("assistant", avatar=AVATARS["assistant"]):
        started = time.perf_counter()
        with st.spinner("Searching your documents..."):
            ok, data = api_request(
                "POST",
                "/rag_chatbot",
                payload={
                    "question": st.session_state.pending,
                    "conversation_id": st.session_state.conversation_id,
                },
                auth=True,
                timeout=300,
            )

    st.session_state.pending = None
    if ok:
        if isinstance(data, dict) and data.get("conversation_id"):
            st.session_state.conversation_id = data["conversation_id"]
        answer = extract_answer(data)
        if answer:
            st.session_state.messages.append({
                "role": "assistant",
                "content": answer,
                "seconds": time.perf_counter() - started,
            })
            remember_conversation()
        else:
            st.session_state.chat_error = "The server returned an empty answer."
    else:
        st.session_state.chat_error = str(data)
    st.rerun()  # re-enable controls and refresh the sidebar


# ---------------------------------------------------------------- Views


def render_sidebar() -> None:
    with st.sidebar:
        st.markdown("## ✨ CRAG Assistant")
        if st.session_state.access_token:
            render_account_panel()
            st.divider()

        health = check_health()
        if not health:
            st.error("🔴 Can't reach the server")
        elif health.get("overall_status") == "healthy":
            st.success("🟢 Online and ready")
        else:
            st.warning(f"🟡 Limited service. Database: {health.get('database', 'unknown')}")


def render_account_panel() -> None:
    busy = bool(st.session_state.pending)
    st.markdown(f"👋 Signed in as **{st.session_state.user_name}**")
    st.button("🧹 New chat", on_click=reset_chat, disabled=busy, width="stretch")

    if st.session_state.previous_chats is None:
        load_history()
        if not st.session_state.access_token:
            st.rerun()

    st.markdown("### 💬 Previous chats")
    if st.session_state.history_error:
        st.caption(f"Couldn't load chats: {st.session_state.history_error}")

    search = st.text_input("Search chats", placeholder="Search by title or message").lower()
    matches = [
        chat for chat in st.session_state.previous_chats or []
        if search in str(chat.get("title", "")).lower()
        or any(search in str(m.get("content", "")).lower() for m in chat.get("messages", []))
    ]
    with st.container(height=260, border=False):
        if not matches:
            st.caption("No matching chats." if search else "No chats yet.")
        for chat in matches:
            title = " ".join(str(chat.get("title") or "Untitled chat").split())
            title = title if len(title) <= 32 else f"{title[:29]}..."
            current = chat["conversation_id"] == st.session_state.conversation_id
            st.button(
                f"{'• ' if current else ''}{title}",
                key=f"chat-{chat['conversation_id']}",
                on_click=open_conversation,
                args=(chat,),
                disabled=busy,
                width="stretch",
            )
    st.button("🔄 Refresh chats", on_click=refresh_history, disabled=busy, width="stretch")

    if st.session_state.messages:
        transcript = "\n\n".join(
            f"## {m['role'].title()}\n\n{m['content']}" for m in st.session_state.messages
        )
        st.download_button(
            "⬇️ Save chat", transcript, "chat.md", "text/markdown",
            on_click="ignore", width="stretch",
        )
    st.button("🚪 Log out", on_click=end_session, width="stretch")


def render_header() -> None:
    subtitle = (
        f"Hi {html.escape(st.session_state.user_name)}, what would you like to know?"
        if st.session_state.access_token
        else "Get answers grounded in your indexed documents."
    )
    st.markdown(
        f'<div class="hero"><h1>✨ CRAG Assistant</h1><p>{subtitle}</p></div>',
        unsafe_allow_html=True,
    )


def render_auth() -> None:
    if st.session_state.notice:
        st.info(st.session_state.notice)
    login_tab, register_tab = st.tabs(["🔐 Log in", "🌱 Create account"])

    with login_tab:
        with st.form("login_form"):
            user_name = st.text_input("Username").strip()
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Log in", width="stretch")
        if submitted:
            if user_name and password:
                login(user_name, password)
            else:
                st.warning("Enter both your username and password.")

    with register_tab:
        with st.form("registration_form"):
            details = {
                "full_name": st.text_input("Full name").strip(),
                "email_id": st.text_input("Email address").strip(),
                "user_name": st.text_input("Choose a username").strip(),
                "password": st.text_input("Choose a password", type="password"),
            }
            confirm = st.text_input("Confirm password", type="password")
            submitted = st.form_submit_button("Create account", width="stretch")
        if submitted:
            if not all(details.values()):
                st.warning("Fill in every field to create your account.")
            elif not EMAIL_PATTERN.match(details["email_id"]):
                st.warning("Enter a valid email address.")
            elif details["password"] != confirm:
                st.warning("The passwords don't match. Type them again.")
            else:
                register(details)


def render_chat() -> None:
    messages = st.session_state.messages
    if not messages:
        st.markdown("### 💡 Try one of these")
        for column, (label, prompt) in zip(st.columns(len(SUGGESTIONS)), SUGGESTIONS.items()):
            column.button(
                label, help=prompt, on_click=queue_question, args=(prompt,), width="stretch"
            )

    st.chat_input(
        "Ask about your documents...",
        key="chat_box",
        on_submit=submit_chat_input,
        disabled=bool(st.session_state.pending),
    )

    for message in messages:
        with st.chat_message(message["role"], avatar=AVATARS[message["role"]]):
            st.markdown(message["content"])
            if "seconds" in message:
                st.caption(f"Answered in {message['seconds']:.1f} s")

    if st.session_state.pending:
        answer_pending_question()
    elif st.session_state.chat_error:
        st.error(st.session_state.chat_error)
        if messages and messages[-1]["role"] == "user":
            st.button("🔁 Try again", on_click=retry_last_question)


# ---------------------------------------------------------------- Entry point


def main() -> None:
    st.set_page_config(page_title="CRAG Assistant", page_icon="✨")
    st.markdown(CSS, unsafe_allow_html=True)
    for key, default in DEFAULT_STATE.items():
        st.session_state.setdefault(key, list(default) if isinstance(default, list) else default)

    render_sidebar()
    render_header()
    if st.session_state.access_token:
        render_chat()
    else:
        render_auth()


if __name__ == "__main__":
    main()