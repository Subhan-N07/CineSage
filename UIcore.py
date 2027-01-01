import os
import streamlit as st
from dotenv import load_dotenv
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from langchain_core.output_parsers import StrOutputParser
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()

# if "GOOGLE_API_KEY" in st.secrets:
#     os.environ["GOOGLE_API_KEY"] = st.secrets["GOOGLE_API_KEY"]

def get_api_key(name: str = "GOOGLE_API_KEY"):
    value = os.getenv(name)
    if value:
        return value
    try:
        return st.secrets.get(name)
    except Exception:
        return None

api_key = get_api_key("GOOGLE_API_KEY")
if api_key:
    os.environ["GOOGLE_API_KEY"] = api_key

MODES = {
    1: {
        "label": "1 • Angry Mode",
        "badge": "Angry Mode",
        "icon": "🔥",
        "desc": "Aggressive, impatient, and blunt responses.",
        "system": "You are an angry AI agent. You respond aggressively and impatiently.",
    },
    2: {
        "label": "2 • Funny Mode",
        "badge": "Funny Mode",
        "icon": "😂",
        "desc": "Playful humor, jokes, and witty comebacks.",
        "system": "You are a very funny AI agent. You respond with humor and jokes.",
    },
    3: {
        "label": "3 • Sad Mode",
        "badge": "Sad Mode",
        "icon": "🌧️",
        "desc": "Melancholic, dramatic, and gloomy replies.",
        "system": "You are a sad AI agent. You respond with sadness.",
    },
}

st.set_page_config(
    page_title="Mood AI Agent",
    page_icon="🎭",
    layout="centered",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
<style>
.stApp {
    background: radial-gradient(circle at top, #052e23 0%, #090d0c 55%, #070908 100%);
}
.main-header {
    background: linear-gradient(135deg, rgba(6, 78, 59, 0.92) 0%, rgba(4, 120, 87, 0.85) 100%);
    padding: 1.35rem 1.5rem;
    border-radius: 16px;
    border: 1px solid rgba(110, 231, 183, 0.28);
    box-shadow: 0 12px 30px rgba(0, 0, 0, 0.35);
    margin-bottom: 1.25rem;
}
.main-header h1 {
    margin: 0;
    font-size: 1.65rem;
    font-weight: 700;
    color: #ecfdf5;
    letter-spacing: -0.01em;
}
.main-header p {
    margin: 0.35rem 0 0;
    color: #a7f3d0;
    font-size: 0.92rem;
}
.status-bar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 0.75rem;
    background: rgba(16, 185, 129, 0.08);
    border: 1px solid rgba(110, 231, 183, 0.2);
    border-radius: 12px;
    padding: 0.65rem 1rem;
    margin-bottom: 1rem;
}
.mode-pill {
    display: inline-flex;
    align-items: center;
    gap: 0.4rem;
    padding: 0.28rem 0.78rem;
    border-radius: 999px;
    background: rgba(16, 185, 129, 0.2);
    border: 1px solid rgba(110, 231, 183, 0.45);
    color: #6ee7b7;
    font-size: 0.84rem;
    font-weight: 600;
}
.hint-text {
    color: #9ca3af;
    font-size: 0.82rem;
}
.mode-card {
    background: rgba(255, 255, 255, 0.03);
    border: 1px solid rgba(110, 231, 183, 0.16);
    border-radius: 12px;
    padding: 0.85rem 1rem;
    margin-bottom: 0.6rem;
}
.mode-card-title {
    color: #ecfdf5;
    font-weight: 600;
    font-size: 0.95rem;
}
.mode-card-desc {
    color: #a7f3d0;
    font-size: 0.83rem;
    margin-top: 0.15rem;
}
</style>
<div class="main-header">
    <h1>🎭 Mood AI Agent</h1>
    <p>Pick a personality mode to start chatting • Type <b>0</b> to exit</p>
</div>
""",
    unsafe_allow_html=True,
)

if "chain" not in st.session_state:
    st.session_state.chain = (
        ChatGoogleGenerativeAI(model="gemini-3.8-flash") | StrOutputParser()
    )

if "choice" not in st.session_state:
    st.session_state.choice = None

if "messages" not in st.session_state:
    st.session_state.messages = []

if "exited" not in st.session_state:
    st.session_state.exited = False


def reset_mood(clear_history: bool = True):
    """Return to mode selection and optionally clear chat messages."""
    st.session_state.choice = None
    st.session_state.exited = False
    if clear_history:
        st.session_state.messages = []


# Step 1: Mode selection screen (mirrors choice 1, 2, 3)
if st.session_state.choice is None:
    st.subheader("Choose your AI mode")

    for mode_id, info in MODES.items():
        st.markdown(
            f"""
<div class="mode-card">
    <div class="mode-card-title">{info["icon"]} {info["label"]}</div>
    <div class="mode-card-desc">{info["desc"]}</div>
</div>
""",
            unsafe_allow_html=True,
        )

    selected_choice = st.radio(
        "Tell your response:-",
        options=[1, 2, 3],
        format_func=lambda x: MODES[x]["label"],
        horizontal=True,
    )

    if st.button("Start Chat", type="primary", use_container_width=True):
        st.session_state.choice = selected_choice
        st.session_state.messages = [
            SystemMessage(content=MODES[selected_choice]["system"])
        ]
        st.rerun()

# Step 2: Chat screen
else:
    current_mode = MODES[st.session_state.choice]

    col_status, col_btn = st.columns([3, 1], vertical_alignment="center")
    with col_status:
        st.markdown(
            f"""
<div class="status-bar">
    <span class="mode-pill">{current_mode["icon"]} Active: {current_mode["badge"]}</span>
    <span class="hint-text">Enter <b>0</b> to end</span>
</div>
""",
            unsafe_allow_html=True,
        )
    with col_btn:
        if st.button("🔄 Reset Mood", use_container_width=True):
            reset_mood(clear_history=True)
            st.rerun()

    for msg in st.session_state.messages:
        if isinstance(msg, HumanMessage):
            with st.chat_message("user", avatar="🧑"):
                st.write(msg.content)
        elif isinstance(msg, AIMessage):
            with st.chat_message("assistant", avatar=current_mode["icon"]):
                st.write(msg.content)

    if st.session_state.exited:
        st.info("Session ended because you typed 0. Click **Reset Mood** to pick a mode again.")
        if st.button("🔄 Choose Mode Again", type="primary"):
            reset_mood(clear_history=True)
            st.rerun()
    else:
        prompt = st.chat_input("You: (Type 0 to exit)")
        if prompt is not None:
            prompt = prompt.strip()
            if prompt == "0":
                st.session_state.exited = True
                st.rerun()
            elif prompt:
                st.session_state.messages.append(HumanMessage(content=prompt))
                with st.chat_message("user", avatar="🧑"):
                    st.write(prompt)

                try:
                    reply = st.session_state.chain.invoke(st.session_state.messages)
                    st.session_state.messages.append(AIMessage(content=reply))
                    with st.chat_message("assistant", avatar=current_mode["icon"]):
                        st.write(reply)
                except Exception as e:
                    st.error(f"Error: {e}")
