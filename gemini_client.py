"""
gemini_client.py
-----------------
A small wrapper around the Google Gemini API (google-generativeai SDK)
that provides convenience functions for common tasks:

- generate_text(): one-shot text generation
- summarize_text(): summarize a longer piece of text
- chat(): multi-turn conversation (stateful)

Usage:
    from gemini_client import GeminiClient

    client = GeminiClient(api_key="YOUR_API_KEY")
    print(client.generate_text("Write a haiku about the sea"))
"""

import os
import google.generativeai as genai


DEFAULT_MODEL = "gemini-2.5-flash"  # fast + cheap, good default for most tasks


class GeminiClient:
    def __init__(self, api_key: str | None = None, model_name: str = DEFAULT_MODEL):
        """
        Initialize the Gemini client.

        Args:
            api_key: Your Gemini API key. If not provided, falls back to the
                     GEMINI_API_KEY environment variable.
            model_name: Which Gemini model to use (default: gemini-1.5-flash).
        """
        api_key = api_key or os.environ.get("GEMINI_API_KEY")
        if not api_key:
            raise ValueError(
                "No API key provided. Pass api_key= or set the "
                "GEMINI_API_KEY environment variable."
            )

        genai.configure(api_key=api_key)
        self.model_name = model_name
        self.model = genai.GenerativeModel(model_name)
        self._chat_session = None

    # ------------------------------------------------------------------
    # Task 1: One-shot text generation
    # ------------------------------------------------------------------
    def generate_text(self, prompt: str, temperature: float = 0.7) -> str:
        """
        Generate text from a single prompt (no conversation history).

        Args:
            prompt: The instruction or question for the model.
            temperature: Creativity level (0.0 = deterministic, 1.0 = creative).

        Returns:
            The generated text as a string.
        """
        response = self.model.generate_content(
            prompt,
            generation_config=genai.types.GenerationConfig(
                temperature=temperature,
            ),
        )
        return response.text

    def generate_text_stream(self, prompt: str, temperature: float = 0.7):
        """
        Same as generate_text(), but yields chunks of text as they
        arrive instead of waiting for the full response.

        Yields:
            str chunks of generated text.
        """
        response = self.model.generate_content(
            prompt,
            generation_config=genai.types.GenerationConfig(
                temperature=temperature,
            ),
            stream=True,
        )
        for chunk in response:
            if chunk.text:
                yield chunk.text

    # ------------------------------------------------------------------
    # Task 2: Summarization
    # ------------------------------------------------------------------
    def summarize_text(self, text: str, style: str = "concise") -> str:
        """
        Summarize a block of text.

        Args:
            text: The text to summarize.
            style: 'concise', 'detailed', or 'bullet-points'.

        Returns:
            The summary as a string.
        """
        style_instructions = {
            "concise": "Summarize the following text in 2-3 sentences.",
            "detailed": "Write a thorough, multi-paragraph summary of the following text.",
            "bullet-points": "Summarize the following text as a list of concise bullet points.",
        }
        instruction = style_instructions.get(style, style_instructions["concise"])

        prompt = f"{instruction}\n\nText:\n{text}"
        response = self.model.generate_content(prompt)
        return response.text

    def summarize_text_stream(self, text: str, style: str = "concise"):
        """
        Same as summarize_text(), but yields chunks of text as they
        arrive instead of waiting for the full response.

        Yields:
            str chunks of summary text.
        """
        style_instructions = {
            "concise": "Summarize the following text in 2-3 sentences.",
            "detailed": "Write a thorough, multi-paragraph summary of the following text.",
            "bullet-points": "Summarize the following text as a list of concise bullet points.",
        }
        instruction = style_instructions.get(style, style_instructions["concise"])

        prompt = f"{instruction}\n\nText:\n{text}"
        response = self.model.generate_content(prompt, stream=True)
        for chunk in response:
            if chunk.text:
                yield chunk.text

    # ------------------------------------------------------------------
    # Task 3: Multi-turn chat
    # ------------------------------------------------------------------
    def start_chat(self, system_instruction: str | None = None):
        """
        Start (or restart) a chat session. Keeps conversation history
        so follow-up questions have context.

        Args:
            system_instruction: Optional persona/instructions for the model.
        """
        model = self.model
        if system_instruction:
            model = genai.GenerativeModel(
                self.model_name, system_instruction=system_instruction
            )
        self._chat_session = model.start_chat(history=[])
        return self._chat_session

    def chat(self, message: str) -> str:
        """
        Send a message in the ongoing chat session. Starts a new
        session automatically if one doesn't exist yet.

        Args:
            message: The user's message.

        Returns:
            The model's reply as a string.
        """
        if self._chat_session is None:
            self.start_chat()

        response = self._chat_session.send_message(message)
        return response.text

    def chat_stream(self, message: str):
        """
        Same as chat(), but yields chunks of text as they arrive
        instead of waiting for the full reply.

        Yields:
            str chunks of the model's reply.
        """
        if self._chat_session is None:
            self.start_chat()

        response = self._chat_session.send_message(message, stream=True)
        for chunk in response:
            if chunk.text:
                yield chunk.text

    def reset_chat(self):
        """Clear the current chat history."""
        self._chat_session = None