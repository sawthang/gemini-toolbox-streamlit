# Gemini Toolbox ✨

A Streamlit-powered web application that demonstrates multiple Google Gemini API capabilities in a clean interface.

## Features

### ✨ Text Generation
Generate responses from any prompt using Gemini models.

### 📝 Summarization
Summarize long text in different formats:

- Concise
- Detailed
- Bullet Points

### 💬 Multi-Turn Chat
Chat with Gemini while maintaining conversation context and history.

### ⚡ Streaming Responses
See responses appear in real-time as they are generated.

### ⚙️ Model Selection
Choose between available Gemini models directly from the UI.

---

## Tech Stack

- Python
- Streamlit
- Google Gemini API
- google-generativeai SDK

---

## Installation

Clone the repository:

```bash
git clone https://github.com/yourusername/gemini-toolbox.git
cd gemini-toolbox
```

Install dependencies:

```bash
pip install -r requirements.txt
```

---

## API Key Setup

Create an environment variable:

### Linux / macOS

```bash
export GEMINI_API_KEY="your-api-key"
```

### Windows (PowerShell)

```powershell
$env:GEMINI_API_KEY="your-api-key"
```

You can also enter the API key directly from the Streamlit sidebar.

Get a Gemini API key from:

https://aistudio.google.com/app/apikey

---

## Run the App

```bash
streamlit run app.py
```

---

## Project Structure

```text
.
├── app.py
├── gemini_client.py
├── requirements.txt
└── README.md
```

---

## Screenshots

Add screenshots here after deployment.

---

## Future Improvements

- Conversation export
- Token usage tracking
- Cost estimation
- Chat history persistence
- PDF summarization
- File upload support

---

## License

MIT License