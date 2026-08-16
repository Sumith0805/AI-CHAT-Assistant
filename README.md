# AI Chat Assistant

A lightweight AI chat assistant with a web UI, built on Flask and the OpenAI API. It goes a step beyond a plain LLM wrapper: when it detects a factual question, it pulls a short summary from Wikipedia's public API first and feeds that to the model as extra context before generating a reply — a simple form of Retrieval-Augmented Generation (RAG).

## What it does

- Conversational chat with rolling memory (last 8 turns)
- Lightweight retrieval augmentation for factual questions ("who is...", "what is...", "define...") via the Wikipedia REST API
- Clean, minimal web chat UI — vanilla HTML/CSS/JS, no build step
- Graceful offline mode: runs and responds even without an API key, so it's demoable without any secrets configured
- Structured logging and error handling around external API calls

## Tech Stack

- **Backend:** Python, Flask
- **LLM:** OpenAI Chat Completions API
- **Retrieval:** Wikipedia REST API
- **Testing:** Pytest, with all outbound HTTP calls mocked (runs fully offline)

## How it works

1. User sends a message from the chat UI
2. A regex checks if the message looks like a factual question (patterns like "who is", "what is", "define"). If so, `fetch_context()` queries Wikipedia's summary API for a relevant extract
3. That extract gets inserted into the message list as context, then the full conversation (system prompt + recent history + context + the new question) is sent to OpenAI's Chat Completions API
4. If no API key is configured, the app falls back to an offline mode that still returns the retrieved Wikipedia context, so the UI and retrieval pipeline stay demoable without secrets

## Getting Started

```bash
git clone https://github.com/Sumith0805/AI-CHAT-Assistant.git
cd ai-chat-assistant

python -m venv venv
source venv/bin/activate      # On Windows: venv\Scripts\activate

pip install -r requirements.txt

cp .env.example .env
# edit .env and add your OPENAI_API_KEY

python app.py
```

Open `http://localhost:5000` and start chatting. No API key yet? It still runs — offline mode kicks in automatically.

## Running tests

```bash
pytest -v
```

## What I'd improve next

- Swap the Wikipedia lookup for a proper vector database (e.g. Pinecone, Chroma) for true document-grounded RAG over custom sources
- Add streaming responses via Server-Sent Events instead of waiting for the full reply
- Persist sessions in Redis/Postgres instead of in-memory, so history survives a server restart

## Author

**Nalla Sumith** — [LinkedIn](https://www.linkedin.com/in/sumithn) | [GitHub](https://github.com/Sumith0805)
