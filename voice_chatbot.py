
import json
import os
import requests
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

API_URL = os.getenv("FASTAPI_URL", "http://127.0.0.1:8999").rstrip("/")

# PAGE CONFIGURATION
st.set_page_config(
    page_title="ROAM AI Assistant",
    page_icon="🌌",
    layout="centered"
)

# CUSTOM DESIGN
st.markdown("""
<style>

/* Main background */
.stApp {
    background: linear-gradient(135deg, #101329, #191b38, #25204a);
    color: white;
}

/* Main content */
.block-container {
    max-width: 950px;
    padding-top: 3rem;
    padding-bottom: 3rem;
}

/* Main heading */
h1 {
    color: #ffffff !important;
    font-size: 48px !important;
    font-weight: 800 !important;
    text-align: center;
    letter-spacing: 5px;
}

/* Subheadings */
h2, h3 {
    color: #d9c7ff !important;
}

/* Normal text */
p, label {
    color: #e0e0f0 !important;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background: #111329;
    border-right: 1px solid #38365d;
}

/* Input fields */
.stTextInput input {
    background-color: #222440 !important;
    color: white !important;
    border: 1px solid #7770bd !important;
    border-radius: 12px !important;
}

/* Buttons */
.stButton button,
.stFormSubmitButton button {
    background: linear-gradient(90deg, #7955db, #a45de5) !important;
    color: white !important;
    border: none !important;
    border-radius: 12px !important;
    padding: 12px !important;
    font-weight: bold !important;
    transition: 0.3s;
}

/* Button hover */
.stButton button:hover,
.stFormSubmitButton button:hover {
    background: linear-gradient(90deg, #9a70f0, #c17aff) !important;
    transform: translateY(-2px);
}

/* Chat messages */
[data-testid="stChatMessage"] {
    background: #222440;
    border: 1px solid #44416d;
    border-radius: 15px;
    padding: 15px;
    margin-bottom: 12px;
}

/* Dividers */
hr {
    border-color: #45416c !important;
}

/* Audio player */
[data-testid="stAudioInput"] {
    background: #222440;
    border-radius: 12px;
    padding: 10px;
}

/* Select box */
.stSelectbox div[data-baseweb="select"] > div {
    background-color: #222440;
    color: white;
    border-radius: 10px;
}

/* Caption */
.stCaption {
    color: #aaa5d1 !important;
    text-align: center;
}

</style>
""", unsafe_allow_html=True)


# ROAM BRANDING
st.markdown("<h1>🌌 ROAM</h1>", unsafe_allow_html=True)

st.markdown(
    "<p style='text-align:center; color:#b8b2e8;'>"
    "Your Intelligent AI Companion"
    "</p>",
    unsafe_allow_html=True
)

st.markdown(
    "<p style='text-align:center; color:#8984b8; font-size:13px;'>"
    "Powered by FastAPI • Groq • Whisper"
    "</p>",
    unsafe_allow_html=True
)

st.divider()


# CHAT HISTORY
if "history" not in st.session_state:
    st.session_state.history = []


# SIDEBAR SETTINGS
with st.sidebar:

    st.markdown("## 🌌 ROAM")

    st.caption("Your AI Assistant")

    st.divider()

    st.subheader("⚙️ Settings")

    api_url = st.text_input(
        "FastAPI server URL",
        API_URL
    ).rstrip("/")

    language = st.selectbox(
        "Microphone language",
        ["auto", "en", "ur"],
        format_func=lambda x: {
            "auto": "Auto detect",
            "en": "English",
            "ur": "Urdu"
        }[x]
    )

    st.divider()

    if st.button("🗑️ Clear conversation", use_container_width=True):
        st.session_state.history = []
        st.rerun()

    st.divider()

    st.caption("ROAM AI Assistant")
    st.caption("Version 1.0")


# CHECK FASTAPI CONNECTION
try:

    health = requests.get(
        f"{api_url}/health",
        timeout=4
    )

    health.raise_for_status()

    health_data = health.json()

    st.success("🟢 ROAM is connected and ready!")

    if not health_data.get("llm_configured", False):
        st.warning("GROQ_API_KEY is missing from the backend .env file.")

except requests.RequestException:

    st.error("Cannot connect to FastAPI.")

    st.code(
        "python -m uvicorn app:app --reload --host 127.0.0.1 --port 8999"
    )

    st.stop()


# CHAT SECTION
st.subheader("💬 Chat with ROAM")

st.write("Ask anything. ROAM is ready to help you.")


# DISPLAY CHAT HISTORY
for item in st.session_state.history:

    with st.chat_message(item["role"]):
        st.markdown(item["content"])


# TEXT INPUT FORM
with st.form("ask_ai_form", clear_on_submit=True):

    user_message = st.text_input(
        "Your question",
        placeholder="Ask ROAM anything..."
    )

    ask_clicked = st.form_submit_button(
        "🚀 Ask ROAM",
        type="primary",
        use_container_width=True
    )


# TEXT AI REQUEST
if ask_clicked:

    if not user_message.strip():

        st.warning("Please type a question first.")

    else:

        previous_history = st.session_state.history[-6:]

        with st.spinner("🌌 ROAM is thinking..."):

            try:

                response = requests.post(
                    f"{api_url}/chat",
                    json={
                        "message": user_message.strip(),
                        "history": previous_history
                    },
                    timeout=90
                )

                response.raise_for_status()

                answer = response.json()["reply"]

                st.session_state.history.extend([
                    {
                        "role": "user",
                        "content": user_message.strip()
                    },
                    {
                        "role": "assistant",
                        "content": answer
                    }
                ])

                st.rerun()

            except requests.RequestException as error:

                st.error(f"Could not get an AI response: {error}")


# MICROPHONE SECTION
st.divider()

st.subheader("🎙️ Talk to ROAM")

st.write("Record your question and let ROAM answer you.")

audio_recording = st.audio_input(
    "Record your question",
    sample_rate=16000
)


# VOICE AI REQUEST
if audio_recording:

    if st.button(
        "🎤 Send voice question",
        type="primary",
        use_container_width=True
    ):

        with st.spinner("🎧 ROAM is listening and preparing your answer..."):

            try:

                response = requests.post(
                    f"{api_url}/voice",

                    files={
                        "file": (
                            "recording.wav",
                            audio_recording.getvalue(),
                            "audio/wav"
                        )
                    },

                    data={
                        "language": language,
                        "history_json": json.dumps(
                            st.session_state.history[-6:]
                        )
                    },

                    timeout=300
                )

                response.raise_for_status()

                result = response.json()

                st.session_state.history.extend([
                    {
                        "role": "user",
                        "content": result["transcript"]
                    },
                    {
                        "role": "assistant",
                        "content": result["reply"]
                    }
                ])

                st.success(
                    f"ROAM heard: {result['transcript']}"
                )

                st.rerun()

            except requests.RequestException as error:

                st.error(f"Voice request failed: {error}")


# FOOTER
st.divider()

st.markdown(
    "<p style='text-align:center; color:#8984b8; font-size:12px;'>"
    "🌌 ROAM AI | Built with Python, FastAPI, Groq and Whisper"
    "</p>",
    unsafe_allow_html=True
)
