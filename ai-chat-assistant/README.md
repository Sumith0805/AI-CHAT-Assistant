# AI Chat Assistant

A lightweight AI-powered chat assistant with a web UI, built with **Flask** and
the **OpenAI API**. It goes beyond a plain LLM wrapper: when it detects a
factual question, it automatically pulls a short summary from **Wikipedia's
public API** and feeds it to the model as extra context (a simple form of
Retrieval-Augmented Generation) before generating a response.

## Features

- Conversational chat with rolling memory (last 8 turns)
- Lightweight retrieval augmentation via the Wikipedia REST API for factual
  questions ("who is...", "what is...", "define...", etc.)
- Clean, minimal web chat UI (vanilla HTML/CSS/JS, no build step)
- Graceful **offline mode** — runs and responds even without an API key, so
  it's fully demoable out of the box
- Structured logging and error handling around all external API calls
- Unit tests with mocked network calls (fast, no API key required to test)

## Tech stack

Python · Flask · OpenAI API · Wikipedia REST API · Requests · Pytest

## Project structure

```
ai-chat-assistant/
├── app.py              # Flask server + API routes
├── chatbot.py           # Core chat logic, LLM calls, retrieval augmentation
├── static/
│   ├── index.html       # Chat UI
│   ├── style.css
│   └── script.js
├── tests/
│   └── test_chatbot.py  # Unit tests (mocked HTTP)
├── requirements.txt
├── .env.example
└── README.md
```

## Getting started

```bash
# 1. Clone and enter the project
git clone https://github.com/<your-username>/ai-chat-assistant.git
cd ai-chat-assistant

# 2. Create a virtual environment
python -m venv venv
source venv/bin/activate      # On Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure your API key
cp .env.example .env
# then edit .env and add your OPENAI_API_KEY

# 5. Run the app
python app.py
```

Open `http://localhost:5000` in your browser and start chatting.

> Don't have an API key yet? The app still runs — it falls back to an
> offline mode that echoes retrieved Wikipedia context, so you can demo the
> UI and retrieval pipeline without any secrets.

## Running tests

```bash
pytest -v
```

All tests mock outbound HTTP calls, so they run fully offline.

## How it works

1. User sends a message from the chat UI.
2. `chatbot.fetch_context()` checks if the message looks like a factual
   question. If so, it queries Wikipedia's summary API for relevant context.
3. The message (plus any retrieved context) is sent to OpenAI's Chat
   Completions API along with recent conversation history.
4. The model's reply is returned to the UI and saved into the session's
   rolling history.

## Possible extensions

- Swap the Wikipedia lookup for a vector database (e.g. Pinecone, Chroma) for
  true document-grounded RAG
- Add streaming responses via Server-Sent Events
- Persist sessions in Redis/Postgres instead of in-memory
- Swap OpenAI for Anthropic/Groq by editing `_call_llm` in `chatbot.py`

## License

MIT
