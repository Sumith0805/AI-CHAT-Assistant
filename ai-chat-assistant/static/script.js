const chatWindow = document.getElementById("chat-window");
const form = document.getElementById("chat-form");
const input = document.getElementById("chat-input");

let sessionId = null;

function appendBubble(text, role, pending = false) {
  const bubble = document.createElement("div");
  bubble.className = `bubble ${role}${pending ? " pending" : ""}`;
  bubble.textContent = text;
  chatWindow.appendChild(bubble);
  chatWindow.scrollTop = chatWindow.scrollHeight;
  return bubble;
}

async function sendMessage(message) {
  appendBubble(message, "user");
  const pendingBubble = appendBubble("Thinking...", "bot", true);

  try {
    const res = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message, session_id: sessionId }),
    });
    const data = await res.json();

    if (!res.ok) {
      throw new Error(data.error || "Request failed");
    }

    sessionId = data.session_id;
    pendingBubble.textContent = data.reply;
    pendingBubble.classList.remove("pending");
  } catch (err) {
    pendingBubble.textContent = `Error: ${err.message}`;
    pendingBubble.classList.remove("pending");
  }
}

form.addEventListener("submit", (e) => {
  e.preventDefault();
  const message = input.value.trim();
  if (!message) return;
  input.value = "";
  sendMessage(message);
});

appendBubble("Hi! Ask me a question to get started.", "bot");
