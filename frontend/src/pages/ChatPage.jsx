import { useEffect, useRef, useState } from "react";
import { useLocation } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { api } from "../api";

export function ChatPage() {
  const { token } = useAuth();
  const location = useLocation();

  const [docs, setDocs] = useState([]);
  const [scope, setScope] = useState(location.state?.documentId ?? "all");
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");
  const [sending, setSending] = useState(false);
  const [error, setError] = useState(null);
  const scrollRef = useRef(null);

  useEffect(() => {
    api.listDocuments(token).then(setDocs).catch(() => {});
  }, [token]);

  useEffect(() => {
    scrollRef.current?.scrollTo({ top: scrollRef.current.scrollHeight, behavior: "smooth" });
  }, [messages]);

  async function handleSend(e) {
    e.preventDefault();
    const query = input.trim();
    if (!query || sending) return;

    setMessages((m) => [...m, { role: "user", content: query }]);
    setInput("");
    setSending(true);
    setError(null);

    try {
      const documentId = scope === "all" ? null : Number(scope);
      const data = await api.chatQuery(token, query, documentId);
      setMessages((m) => [...m, { role: "assistant", content: data.answer, sources: data.sources }]);
    } catch (err) {
      setError(err.message);
    } finally {
      setSending(false);
    }
  }

  return (
    <div className="page">
      <h1 className="page-title">Ask</h1>
      <p className="page-subtitle">
        Ask about a single document, or switch to "All documents" for questions like
        "what's the total capital called across all my funds" — that one runs a
        per-document lookup and sums the results.
      </p>

      <div className="chat-scope">
        <select value={scope} onChange={(e) => setScope(e.target.value)}>
          <option value="all">All documents</option>
          {docs.map((d) => (
            <option key={d.id} value={d.id}>{d.filename}</option>
          ))}
        </select>
      </div>

      <div className="card chat-layout">
        <div className="chat-messages" ref={scrollRef}>
          {messages.length === 0 && (
            <div className="empty-state">
              <div className="empty-state-title">No questions yet</div>
              <div>Try: "What's the management fee?" or "What's the total capital called?"</div>
            </div>
          )}
          {messages.map((m, i) => (
            <div key={i} className={`msg msg-${m.role}`}>
              {m.content}
              {m.sources && m.sources.length > 0 && (
                <div className="msg-sources">
                  {m.sources.map((s) => (
                    <span key={s} className="doc-ref">DOC-{String(s).padStart(4, "0")}</span>
                  ))}
                </div>
              )}
            </div>
          ))}
        </div>

        {error && <div className="auth-error" style={{ margin: "0 18px 12px" }}>{error}</div>}

        <form className="chat-input-row" style={{ padding: "0 18px 18px" }} onSubmit={handleSend}>
          <input
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="Ask about a fund term, fee, or total…"
            disabled={sending}
          />
          <button className="btn btn-primary" type="submit" disabled={sending}>
            {sending && <span className="spinner" />}
            Send
          </button>
        </form>
      </div>
    </div>
  );
}
