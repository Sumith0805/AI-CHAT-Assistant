"""
Unit tests for chatbot.py.

These tests mock all outbound HTTP calls, so they run offline and are safe
for CI. Run with:  pytest -v
"""

from unittest.mock import patch, MagicMock

import chatbot


def test_offline_reply_without_api_key(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    session = chatbot.ChatSession()

    reply = chatbot.get_response(session, "Hello there")

    assert "offline mode" in reply.lower()
    assert session.history[0]["role"] == "user"
    assert session.history[-1]["role"] == "assistant"


def test_extract_topic_strips_trigger_words():
    assert chatbot._extract_topic("Who is Ada Lovelace?") == "Ada Lovelace"
    assert chatbot._extract_topic("What is quantum computing") == "quantum computing"
    assert chatbot._extract_topic("define") is None


@patch("chatbot.requests.get")
def test_fetch_context_returns_extract_on_success(mock_get):
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {"extract": "Ada Lovelace was a mathematician."}
    mock_get.return_value = mock_response

    context = chatbot.fetch_context("Who is Ada Lovelace?")

    assert context == "Ada Lovelace was a mathematician."


@patch("chatbot.requests.get")
def test_fetch_context_returns_none_on_failure(mock_get):
    mock_get.side_effect = chatbot.requests.RequestException("network down")

    context = chatbot.fetch_context("Who is Ada Lovelace?")

    assert context is None


def test_fetch_context_skips_non_factual_messages():
    assert chatbot.fetch_context("thanks, that's helpful!") is None


@patch("chatbot._call_llm", return_value="Mocked LLM answer")
def test_get_response_uses_llm_when_key_present(mock_call_llm, monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    session = chatbot.ChatSession()

    reply = chatbot.get_response(session, "Tell me a joke")

    assert reply == "Mocked LLM answer"
    mock_call_llm.assert_called_once()


def test_session_history_is_trimmed(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    session = chatbot.ChatSession()

    for i in range(chatbot.MAX_HISTORY_TURNS * 2 + 5):
        chatbot.get_response(session, f"message {i}")

    assert len(session.history) <= chatbot.MAX_HISTORY_TURNS * 2
