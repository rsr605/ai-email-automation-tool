import { useState, useRef, useEffect } from "react";
import { api } from "../api";
import { X, Send, MessageCircle } from "lucide-react";

export default function ChatSidebar({ open, onClose }) {
  const [messages, setMessages] = useState([
    {
      role: "assistant",
      content: "Hi! I'm your inbox AI. Ask me anything about your emails — e.g. \"What did Sarah say about the budget?\" or \"Summarize my unread emails\".",
    },
  ]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const scrollRef = useRef(null);

  useEffect(() => {
    if (scrollRef.current) {
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
    }
  }, [messages]);

  const handleSend = async () => {
    if (!input.trim() || loading) return;
    const userMsg = { role: "user", content: input.trim() };
    setMessages((m) => [...m, userMsg]);
    setInput("");
    setLoading(true);
    try {
      const res = await api.chat(userMsg.content);
      setMessages((m) => [
        ...m,
        { role: "assistant", content: res.answer, relatedEmails: res.related_email_ids },
      ]);
    } catch (e) {
      setMessages((m) => [
        ...m,
        { role: "assistant", content: "Sorry, I couldn't process that. Please try again." },
      ]);
    } finally {
      setLoading(false);
    }
  };

  const suggestions = [
    "What are my most urgent emails?",
    "Summarize unread from this week",
    "Who owes me a reply?",
  ];

  return (
    <>
      {/* Backdrop */}
      {open && <div className="chat-backdrop" onClick={onClose} />}

      {/* Panel */}
      <div className={`chat-sidebar ${open ? "open" : ""}`}>
        <div className="chat-header">
          <div className="flex items-center gap-2">
            <MessageCircle size={18} className="text-brand-600" />
            <span className="font-semibold text-sm">Inbox AI</span>
          </div>
          <button onClick={onClose} className="chat-close-btn">
            <X size={18} />
          </button>
        </div>

        <div className="chat-messages" ref={scrollRef}>
          {messages.map((msg, i) => (
            <div key={i} className={`chat-msg ${msg.role}`}>
              <div className="chat-msg-content">{msg.content}</div>
              {msg.relatedEmails && msg.relatedEmails.length > 0 && (
                <div className="chat-related">
                  {msg.relatedEmails.map((id) => (
                    <a key={id} href={`/#/emails/${id}`} className="chat-related-link">
                      View email #{id}
                    </a>
                  ))}
                </div>
              )}
            </div>
          ))}
          {loading && (
            <div className="chat-msg assistant">
              <div className="chat-typing">
                <span></span><span></span><span></span>
              </div>
            </div>
          )}
        </div>

        {messages.length <= 1 && (
          <div className="chat-suggestions">
            {suggestions.map((s) => (
              <button key={s} className="chat-suggestion-btn" onClick={() => setInput(s)}>
                {s}
              </button>
            ))}
          </div>
        )}

        <div className="chat-input-area">
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && handleSend()}
            placeholder="Ask about your emails…"
            className="chat-input"
          />
          <button onClick={handleSend} disabled={loading || !input.trim()} className="chat-send-btn">
            <Send size={16} />
          </button>
        </div>
      </div>
    </>
  );
}
