import { useState, useEffect, useCallback } from "react";
import { api } from "../api";

/**
 * Displays a thread/conversation view: all emails sharing a thread_id.
 * Props:
 *   threadId  — the thread identifier
 *   onSelectEmail — callback when an email in the thread is clicked
 */
export default function ThreadView({ threadId, onSelectEmail }) {
  const [emails, setEmails] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const loadThread = useCallback(async () => {
    if (!threadId) return;
    setLoading(true);
    setError(null);
    try {
      const res = await api.getEmails({ thread_id: threadId });
      setEmails(res.emails || []);
    } catch (err) {
      setError("Failed to load thread");
    } finally {
      setLoading(false);
    }
  }, [threadId]);

  useEffect(() => {
    loadThread();
  }, [loadThread]);

  if (loading) return <div className="thread-loading">Loading thread…</div>;
  if (error) return <div className="thread-error">{error}</div>;
  if (emails.length <= 1) return null;

  return (
    <div className="thread-container">
      <div className="thread-header">
        <span className="thread-icon">💬</span>
        <span className="thread-count">{emails.length} messages in this thread</span>
      </div>
      <div className="thread-messages">
        {emails.map((email, idx) => (
          <div
            key={email.id}
            className={`thread-message ${email.is_outgoing ? "outgoing" : "incoming"}`}
            onClick={() => onSelectEmail?.(email.id)}
          >
            <div className="thread-msg-meta">
              <span className="thread-msg-from">
                {email.is_outgoing ? "You" : email.sender_name || email.sender}
              </span>
              <span className="thread-msg-date">
                {new Date(email.received_at || email.created_at).toLocaleString()}
              </span>
            </div>
            <div className="thread-msg-preview">
              {email.subject}
            </div>
            {email.ai_summary && (
              <div className="thread-msg-summary">{email.ai_summary}</div>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}
