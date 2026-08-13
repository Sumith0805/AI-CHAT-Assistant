"""
app.py
------
Flask server for the AI Chat Assistant.

Routes
======
GET  /                -> serves the chat UI (static/index.html)
POST /api/chat         -> { "session_id": str, "message": str } -> { "reply": str }

Sessions are kept in memory keyed by a client-generated session_id (a random
token the frontend creates and stores in localStorage-free memory for the
tab's lifetime). This keeps the demo dependency-free; swap in Redis/a DB for
production use.
"""

from __future__ import annotations

import uuid
import logging

from flask import Flask, request, jsonify, send_from_directory

from chatbot import ChatSession, get_response

app = Flask(__name__, static_folder="static", static_url_path="")
logger = logging.getLogger("app")

# In-memory session store: { session_id: ChatSession }
SESSIONS: dict[str, ChatSession] = {}


@app.get("/")
def index():
    return send_from_directory(app.static_folder, "index.html")


@app.post("/api/chat")
def chat():
    payload = request.get_json(silent=True) or {}
    message = (payload.get("message") or "").strip()
    session_id = payload.get("session_id") or str(uuid.uuid4())

    if not message:
        return jsonify({"error": "message is required"}), 400

    session = SESSIONS.setdefault(session_id, ChatSession())
    reply = get_response(session, message)

    return jsonify({"session_id": session_id, "reply": reply})


@app.get("/api/health")
def health():
    return jsonify({"status": "ok"})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
