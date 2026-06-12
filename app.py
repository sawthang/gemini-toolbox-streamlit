"""
app.py
------
A Streamlit web app that demonstrates several Gemini API tasks:

1. Text Generation - free-form prompt -> response
2. Summarization - paste text, get a summary in different styles
3. Chat - multi-turn conversation with memory

Run with:
    streamlit run app.py

Set your API key either via environment variable:
    export GEMINI_API_KEY="your-key-here"
or paste it into the sidebar field when the app is running.
"""

import os
import streamlit as st
from gemini_client import GeminiClient, DEFAULT_MODEL


st.set_page_config(page_title="Gemini Toolbox", page_icon="✨", layout="centered")

# ----------------------------------------------------------------------
# Sidebar: API key + model settings
# ----------------------------------------------------------------------
st.sidebar.title("⚙️ Settings")

api_key_input = st.sidebar.text_input(
    "Gemini API Key",
    value=os.environ.get("GEMINI_API_KEY", ""),
    type="password",
    help="Get a key from https://aistudio.google.com/app/apikey",
)

model_name = st.sidebar.selectbox(
    "Model",
    options=["gemini-2.5-flash", "gemini-2.5-pro", "gemini-2.5-flash-lite", "gemini-3.5-flash"],
    index=0,
    help="Flash = faster/cheaper, Pro = higher quality.",
)

st.sidebar.markdown("---")
task = st.sidebar.radio(
    "Choose a task",
    options=["Text Generation", "Summarization", "Chat"],
)


def get_client():
    """Create (and cache) a GeminiClient using the current sidebar settings."""
    if not api_key_input:
        st.error("Please enter your Gemini API key in the sidebar.")
        st.stop()

    cache_key = (api_key_input, model_name)
    if (
        "client" not in st.session_state
        or st.session_state.get("client_key") != cache_key
    ):
        try:
            st.session_state.client = GeminiClient(
                api_key=api_key_input, model_name=model_name
            )
            st.session_state.client_key = cache_key
        except Exception as e:
            st.error(f"Failed to initialize Gemini client: {e}")
            st.stop()

    return st.session_state.client


# ----------------------------------------------------------------------
# Task 1: Text Generation
# ----------------------------------------------------------------------
if task == "Text Generation":
    st.title("✨ Text Generation")
    st.write("Enter any prompt and Gemini will generate a response.")

    prompt = st.text_area("Prompt", height=150, placeholder="e.g. Write a short story about a robot learning to paint")
    temperature = st.slider("Creativity (temperature)", 0.0, 1.0, 0.7, 0.05)

    if st.button("Generate", type="primary"):
        if not prompt.strip():
            st.warning("Please enter a prompt.")
        else:
            client = get_client()
            st.markdown("### Result")
            try:
                st.write_stream(client.generate_text_stream(prompt, temperature=temperature))
            except Exception as e:
                st.error(f"Error: {e}")


# ----------------------------------------------------------------------
# Task 2: Summarization
# ----------------------------------------------------------------------
elif task == "Summarization":
    st.title("📝 Summarization")
    st.write("Paste in a block of text and get a summary.")

    text_to_summarize = st.text_area("Text to summarize", height=250)
    style = st.selectbox("Summary style", ["concise", "detailed", "bullet-points"])

    if st.button("Summarize", type="primary"):
        if not text_to_summarize.strip():
            st.warning("Please paste in some text.")
        else:
            client = get_client()
            st.markdown("### Summary")
            try:
                st.write_stream(client.summarize_text_stream(text_to_summarize, style=style))
            except Exception as e:
                st.error(f"Error: {e}")


# ----------------------------------------------------------------------
# Task 3: Chat
# ----------------------------------------------------------------------
elif task == "Chat":
    st.title("💬 Chat")
    st.write("Have a multi-turn conversation. Gemini will remember context.")

    system_instruction = st.text_input(
        "System instruction (optional)",
        placeholder="e.g. You are a helpful coding tutor.",
    )

    if "messages" not in st.session_state:
        st.session_state.messages = []

    col1, col2 = st.columns([1, 1])
    with col1:
        if st.button("🔄 Reset conversation"):
            st.session_state.messages = []
            client = get_client()
            client.reset_chat()
            if system_instruction:
                client.start_chat(system_instruction=system_instruction)
            st.rerun()

    # Display chat history
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.write(msg["content"])

    # Chat input
    user_input = st.chat_input("Type your message...")
    if user_input:
        client = get_client()

        # Initialize chat session with system instruction if this is the first message
        if not st.session_state.messages and system_instruction:
            client.start_chat(system_instruction=system_instruction)

        st.session_state.messages.append({"role": "user", "content": user_input})
        with st.chat_message("user"):
            st.write(user_input)

        with st.chat_message("assistant"):
            try:
                reply = st.write_stream(client.chat_stream(user_input))
                st.session_state.messages.append({"role": "assistant", "content": reply})
            except Exception as e:
                st.error(f"Error: {e}")