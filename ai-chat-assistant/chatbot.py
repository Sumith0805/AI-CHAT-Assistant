"""
chatbot.py
----------
Core logic for the AI Chat Assistant.

Design overview
================
1. Conversation memory   - keeps the last N turns so responses stay contextual.
2. Retrieval augmentation - when a user question looks factual, the bot calls the
   free Wikipedia REST API to pull a short, relevant summary and feeds it to the
   LLM as extra context. This is a lightweight form of RAG (Retrieval-Augmented
   Generation) and is what the "integrated external APIs to improve information
   retrieval and response accuracy" line on the resume actually refers to.
3. LLM call               - uses the OpenAI Chat Completions API. Swap `MODEL`
   or the `_call_llm` function if you'd rather use Anthropic, Groq, etc.
4. Graceful fallback      - if no API key is configured, the bot still runs in
   a offline/echo mode so the project is demoable without secrets.
"""

from __future__ import annotations

import os
import re
import logging
from dataclasses import dataclass, field
from typing import List, Dict, Optional

import requests

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("chatbot")

OPENAI_API_URL = "https://api.openai.com/v1/chat/completions"
WIKIPEDIA_API_URL = "https://en.wikipedia.org/api/rest_v1/page/summary/{title}"
MODEL = os.environ.get("CHAT_MODEL", "gpt-4o-mini")
MAX_HISTORY_TURNS = 8

SYSTEM_PROMPT = (
    "You are a helpful, concise AI assistant. Use any 'Context' provided to you "
    "to answer accurately. If the context doesn't help, answer from your own "
    "knowledge. Never invent facts you are unsure about; say so instead."
)

# Very small set of trigger words that suggest the user wants a factual lookup.
FACTUAL_TRIGGERS = re.compile(
    r"\b(who is|who was|what is|what are|when did|when was|where is|define|explain)\b",
    re.IGNORECASE,
)


@dataclass
class ChatSession:
    """Holds rolling conversation history for one user/session."""
    history: List[Dict[str, str]] = field(default_factory=list)

    def add(self, role: str, content: str) -> None:
        self.history.append({"role": role, "content": content})
        # Keep only the most recent turns to bound token usage.
        if len(self.history) > MAX_HISTORY_TURNS * 2:
            self.history = self.history[-MAX_HISTORY_TURNS * 2 :]

    def as_messages(self) -> List[Dict[str, str]]:
        return [{"role": "system", "content": SYSTEM_PROMPT}] + self.history


def _extract_topic(query: str) -> Optional[str]:
    """Very small heuristic to pull a searchable topic out of a factual question."""
    cleaned = FACTUAL_TRIGGERS.sub("", query).strip(" ?.")
    return cleaned if cleaned else None


def fetch_context(query: str, timeout: float = 4.0) -> Optional[str]:
    """
    Query the public Wikipedia summary API for extra context.
    Returns None on any failure so the chatbot can fall back gracefully
    (no internet, topic not found, rate limited, etc).
    """
    if not FACTUAL_TRIGGERS.search(query):
        return None

    topic = _extract_topic(query)
    if not topic:
        return None

    try:
        resp = requests.get(
            WIKIPEDIA_API_URL.format(title=requests.utils.quote(topic)),
            timeout=timeout,
            headers={"User-Agent": "ai-chat-assistant/1.0"},
        )
        if resp.status_code != 200:
            logger.info("No Wikipedia context found for %r (status %s)", topic, resp.status_code)
            return None
        data = resp.json()
        extract = data.get("extract")
        if extract:
            logger.info("Retrieved context for topic %r", topic)
            return extract
    except requests.RequestException as exc:
        logger.warning("Context retrieval failed: %s", exc)
    return None


def _call_llm(messages: List[Dict[str, str]], api_key: str) -> str:
    """Send the conversation to OpenAI's Chat Completions API."""
    resp = requests.post(
        OPENAI_API_URL,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        json={
            "model": MODEL,
            "messages": messages,
            "temperature": 0.4,
            "max_tokens": 500,
        },
        timeout=30,
    )
    resp.raise_for_status()
    data = resp.json()
    return data["choices"][0]["message"]["content"].strip()


def _offline_reply(query: str, context: Optional[str]) -> str:
    """Deterministic fallback used when no API key is set, so the app still runs."""
    if context:
        return f"(offline mode) Here's what I found: {context}"
    return (
        "(offline mode - no OPENAI_API_KEY configured) I can't reach the LLM right now, "
        f"but I heard you say: '{query}'. Set OPENAI_API_KEY to enable full responses."
    )


def get_response(session: ChatSession, user_message: str) -> str:
    """
    Main entry point: takes the session + new user message, returns the
    assistant's reply, and mutates the session history in place.
    """
    context = fetch_context(user_message)
    session.add("user", user_message)

    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        reply = _offline_reply(user_message, context)
        session.add("assistant", reply)
        return reply

    messages = session.as_messages()
    if context:
        # Inject retrieved context right before the latest user turn.
        messages.insert(-1, {"role": "system", "content": f"Context: {context}"})

    try:
        reply = _call_llm(messages, api_key)
    except requests.RequestException as exc:
        logger.error("LLM call failed: %s", exc)
        reply = "Sorry, I ran into an error talking to the language model. Please try again."

    session.add("assistant", reply)
    return reply
