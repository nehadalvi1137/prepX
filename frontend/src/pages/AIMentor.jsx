import { useState, useEffect, useRef } from "react";
import api from "../api";
import AppLayout from "../components/AppLayout";
import "./AIMentor.css";

const QUICK = [
  { label: "💡 Explain a concept", text: "Explain this concept in simple words: " },
  { label: "💻 DSA help", text: "Help me with this DSA problem: " },
  { label: "🧭 Career guidance", text: "I am a 3rd-year IT student. Give me career guidance for placements." },
  { label: "📅 Generate study plan", text: "Make a 4-week placement study plan for me covering DSA, aptitude and core subjects." },
];

function renderText(text) {
  return text.split("\n").map((line, i) => {
    const parts = line.split(/(\*\*[^*]+\*\*)/g);
    return (
      <p key={i} className="am-line">
        {parts.map((part, j) =>
          part.startsWith("**") && part.endsWith("**") ? (
            <strong key={j}>{part.slice(2, -2)}</strong>
          ) : (
            part
          )
        )}
      </p>
    );
  });
}

function AIMentor() {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");
  const [sending, setSending] = useState(false);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);
  const bottomRef = useRef(null);
  const inputRef = useRef(null);

  useEffect(() => {
    api
      .get("/mentor/history")
      .then((res) => setMessages(res.data.messages))
      .catch(() => setError("Could not load chat. Please login again."))
      .finally(() => setLoading(false));
  }, []);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, sending]);

  const send = async () => {
    const text = input.trim();
    if (!text || sending) return;

    setError("");
    setInput("");
    setMessages((prev) => [...prev, { role: "user", text: text }]);
    setSending(true);

    try {
      const res = await api.post("/mentor/chat", { message: text });
      setMessages((prev) => [...prev, { role: "mentor", text: res.data.reply }]);
    } catch (err) {
      const msg =
        err.response?.data?.message || "Something went wrong. Please try again.";
      setError(msg);
    }
    setSending(false);
  };

  const onKeyDown = (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      send();
    }
  };

  const handleQuick = (text) => {
    setInput(text);
    inputRef.current?.focus();
  };

  const clearChat = async () => {
    try {
      await api.post("/mentor/clear");
      setMessages([]);
      setError("");
    } catch {
      setError("Could not clear the chat.");
    }
  };

  return (
    <AppLayout>
      <div className="am-wrapper">
        <div className="am-head">
          <div>
            <h1 className="am-title">AI Mentor</h1>
            <p className="am-sub">
              Ask doubts, get career guidance and study plans.
            </p>
          </div>
          <button className="btn am-clear" onClick={clearChat}>
            🗑 Clear chat
          </button>
        </div>

        <div className="am-body">
          <div className="am-quick">
            <p className="am-sub">Quick start</p>
            {QUICK.map((q) => (
              <button
                key={q.label}
                className="am-quick-btn"
                onClick={() => handleQuick(q.text)}
              >
                {q.label}
              </button>
            ))}
            <p className="am-note">
              AI can make mistakes. Check important facts, and see the
              company's official careers page for hiring details.
            </p>
          </div>

          <div className="am-chat">
            <div className="am-messages">
              {loading && <p className="am-sub">Loading...</p>}

              {!loading && messages.length === 0 && (
                <div className="am-empty">
                  <span className="am-empty-icon">🤖</span>
                  <h3>Hi! I'm your PREPX AI Mentor.</h3>
                  <p className="am-sub">
                    Pick a quick start on the left or type your question below.
                  </p>
                </div>
              )}

              {messages.map((m, index) => (
                <div
                  key={index}
                  className={m.role === "user" ? "am-row user" : "am-row"}
                >
                  {m.role !== "user" && <span className="am-avatar">🤖</span>}
                  <div
                    className={
                      m.role === "user" ? "am-bubble user" : "am-bubble"
                    }
                  >
                    {renderText(m.text)}
                  </div>
                </div>
              ))}

              {sending && (
                <div className="am-row">
                  <span className="am-avatar">🤖</span>
                  <div className="am-bubble am-typing">
                    <span></span>
                    <span></span>
                    <span></span>
                  </div>
                </div>
              )}

              <div ref={bottomRef} />
            </div>

            {error && <p className="am-error">{error}</p>}

            <div className="am-input-row">
              <textarea
                ref={inputRef}
                className="am-input"
                rows={2}
                maxLength={1000}
                placeholder="Type your message... (Enter to send, Shift+Enter for a new line)"
                value={input}
                onChange={(e) => setInput(e.target.value)}
                onKeyDown={onKeyDown}
              />
              <button
                className="btn btn-primary am-send"
                onClick={send}
                disabled={sending || !input.trim()}
              >
                Send ➤
              </button>
            </div>
          </div>
        </div>
      </div>
    </AppLayout>
  );
}

export default AIMentor;