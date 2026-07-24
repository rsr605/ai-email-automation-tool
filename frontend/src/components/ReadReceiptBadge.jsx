import { useState, useEffect } from "react";
import { api } from "../api";

/**
 * Shows read receipt status for a sent reply.
 * Polls the tracking endpoint to see if the recipient opened the email.
 */
export default function ReadReceiptBadge({ replyId }) {
  const [status, setStatus] = useState("pending"); // pending | opened | error
  const [openCount, setOpenCount] = useState(0);
  const [openedAt, setOpenedAt] = useState(null);

  useEffect(() => {
    if (!replyId) return;
    let active = true;

    const check = async () => {
      try {
        const res = await api.getTrackingStatus(replyId);
        if (!active) return;
        if (res.opened_at) {
          setStatus("opened");
          setOpenCount(res.open_count || 1);
          setOpenedAt(res.opened_at);
        }
      } catch {
        // Not tracked or endpoint unavailable
      }
    };

    check();
    const interval = setInterval(check, 60000); // poll every 60s

    return () => {
      active = false;
      clearInterval(interval);
    };
  }, [replyId]);

  if (status === "pending") {
    return (
      <span className="read-receipt pending" title="Waiting for recipient to open">
        ✓ Delivered
      </span>
    );
  }
  if (status === "opened") {
    return (
      <span className="read-receipt opened" title={`Opened ${openCount}× — ${new Date(openedAt).toLocaleString()}`}>
        ✓✓ Read {openCount > 1 ? `(${openCount}×)` : ""}
      </span>
    );
  }
  return null;
}
