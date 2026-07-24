import { useState, useEffect, useRef } from "react";

/**
 * Shows a toast notification after sending a reply.
 * Gives user 10 seconds to click "Undo" before the send is finalized.
 *
 * Props:
 *   replyId   — the reply ID to undo
 *   subject   — for display
 *   onUndo    — called when user clicks Undo (calls API)
 *   onExpire  — called when countdown reaches 0
 *   onClose   — called to dismiss toast
 */
export default function UndoSendToast({ replyId, subject, onUndo, onExpire, onClose }) {
  const [countdown, setCountdown] = useState(10);
  const expiredRef = useRef(false);

  useEffect(() => {
    if (countdown <= 0 && !expiredRef.current) {
      expiredRef.current = true;
      onExpire?.();
      return;
    }
    const timer = setTimeout(() => setCountdown((c) => c - 1), 1000);
    return () => clearTimeout(timer);
  }, [countdown, onExpire]);

  return (
    <div className="undo-send-toast">
      <div className="undo-toast-content">
        <span className="undo-toast-text">
          Reply sent{subject ? ` to "${subject.slice(0, 30)}${subject.length > 30 ? "…" : ""}"` : ""}
        </span>
        {countdown > 0 ? (
          <button className="undo-btn" onClick={() => { expiredRef.current = true; onUndo?.(); }}>
            Undo <span className="undo-countdown">({countdown})</span>
          </button>
        ) : (
          <span className="undo-expired">Sent</span>
        )}
      </div>
      {countdown <= 0 && (
        <button className="undo-close-btn" onClick={onClose}>✕</button>
      )}
    </div>
  );
}

