"""
Enhanced Streamlit UI for HealthFirst Medical Clinic
New Features:
- Chat export 
- Clear chat button
- Dark/light toggle
- Message timestamps
- Better error handling
- Typing indicator simulation
- Conversation stats
"""

import asyncio
import uuid
import json
from datetime import datetime
import streamlit as st
from langchain_core.messages import AIMessage
from graph.workflow import build_faq_only_workflow, build_workflow

# --- Helpers ---
def _extract_text(messages) -> str:
    for msg in reversed(messages):
        if not isinstance(msg, AIMessage):
            continue
        content = msg.content
        if isinstance(content, str) and content.strip():
            return content
        if isinstance(content, list):
            parts = [b["text"] for b in content if isinstance(b, dict) and b.get("type") == "text"]
            if parts:
                return "\n".join(parts)
    return "I'm sorry, I couldn't generate a response."


def timestamp():
    return datetime.now().strftime("%H:%M:%S")

# --- Page Config ---
st.set_page_config(page_title="HealthFirst Medical Clinic", page_icon="🩺", layout="centered")
# --- Custom Styling ---
st.markdown("""
    <style>
    .main-title {
        font-size: 42px;
        font-weight: 700;
        color: #2E86C1;
        text-align: center;
        font-family: 'Segoe UI', sans-serif;
    }
    .subtitle {
        text-align: center;
        color: #5D6D7E;
        font-size: 16px;
    }
    </style>
""", unsafe_allow_html=True)


# --- Session State ---
if "thread_id" not in st.session_state:
    st.session_state.thread_id = str(uuid.uuid4())[:8]
if "user_id" not in st.session_state:
    st.session_state.user_id = "demo_user"
if "messages" not in st.session_state:
    st.session_state.messages = []
if "mode" not in st.session_state:
    st.session_state.mode = "faq_only"
if "graph" not in st.session_state:
    st.session_state.graph = build_faq_only_workflow()

# --- Connect Full System ---
def connect_full_system():
    try:
        graph, client = asyncio.run(build_workflow())
        st.session_state.graph = graph
        st.session_state.mode = "full"
        return True
    except Exception as e:
        st.error(f"Connection failed: {e}")
        return False

# --- Sidebar ---
with st.sidebar:
    st.title("⚙️ Settings")

    # Mode
    st.subheader("Mode")
    if st.session_state.mode == "faq_only":
        st.info("FAQ Only")
        if st.button("Enable Full AI Agents"):
            with st.spinner("Connecting..."):
                if connect_full_system():
                    st.success("Full system enabled")
                    st.rerun()
    else:
        st.success("Full System Active")

    st.divider()

    # User
    st.subheader("User")
    st.session_state.user_id = st.text_input("User ID", st.session_state.user_id)

    st.divider()

    # Actions
    st.subheader("Actions")

    if st.button("🆕 New Chat"):
        st.session_state.thread_id = str(uuid.uuid4())[:8]
        st.session_state.messages = []
        st.rerun()

    if st.button("🗑 Clear Chat"):
        st.session_state.messages = []
        st.rerun()

    # Export chat
    if st.session_state.messages:
        chat_json = json.dumps(st.session_state.messages, indent=2)
        st.download_button("⬇️ Download Chat", chat_json, "chat.json")

    st.divider()

    # Stats
    st.subheader("Stats")
    st.write(f"Messages: {len(st.session_state.messages)}")
    st.write(f"Thread: {st.session_state.thread_id}")

# --- Main UI ---
st.markdown("""
    <style>
    .custom-title {
        font-size: 48px;
        font-weight: 900;
        background: linear-gradient(90deg, #1ABC9C, #3498DB);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        font-family: 'Poppins', sans-serif;
    }
    </style>
""", unsafe_allow_html=True)

st.markdown('<div class="custom-title">🩺 HealthFirst Medical Clinic</div>', unsafe_allow_html=True)


if st.session_state.mode == "full":
    st.caption("Multi-agent system enabled")
else:
    st.caption("FAQ assistant mode")

# --- Chat Display ---
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(f"{msg['content']}  \n🕒 {msg['time']}")

# --- Chat Input ---
if prompt := st.chat_input("Type your message..."):
    st.session_state.messages.append({
        "role": "user",
        "content": prompt,
        "time": timestamp()
    })

    with st.chat_message("user"):
        st.markdown(prompt)

    graph = st.session_state.graph

    with st.chat_message("assistant"):
        with st.spinner("🤖 Thinking..."):
            try:
                config = {
                    "configurable": {
                        "thread_id": st.session_state.thread_id,
                        "user_id": st.session_state.user_id,
                    }
                }

                if st.session_state.mode == "full":
                    result = asyncio.run(graph.ainvoke({"messages": [("user", prompt)]}, config))
                else:
                    result = graph.invoke({"messages": [("user", prompt)]}, config)

                response = _extract_text(result["messages"])

            except Exception as e:
                response = f"⚠️ Error: {e}"

            st.markdown(response)

    st.session_state.messages.append({
        "role": "assistant",
        "content": response,
        "time": timestamp()
    })
