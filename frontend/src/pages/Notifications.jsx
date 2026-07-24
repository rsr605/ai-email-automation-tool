import { useState, useEffect, useCallback } from "react";
import { api } from "../api";
import { Check, Bell, BellOff, Trash2 } from "lucide-react";

export default function Notifications() {
  const [notifications, setNotifications] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [unreadOnly, setUnreadOnly] = useState(false);

  const fetch = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await api.listNotifications(unreadOnly);
      setNotifications(data || []);
    } catch (e) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  }, [unreadOnly]);

  useEffect(() => { fetch(); }, [fetch]);

  const markRead = async (id) => {
    try {
      await api.markNotificationRead(id);
      fetch();
    } catch (e) { setError(e.message); }
  };

  const markAllRead = async () => {
    try {
      await api.markAllNotificationsRead();
      fetch();
    } catch (e) { setError(e.message); }
  };

  const iconFor = (type) => {
    const map = {
      email_received: "📥",
      reply_sent: "✉️",
      follow_up_due: "⏰",
      ai_analysis: "🤖",
      automation_triggered: "⚡",
      mention: "👤",
      email_opened: "👁️",
      scheduled_sent: "📅",
    };
    return map[type] || "🔔";
  };

  return (
    <div className="p-8 max-w-4xl mx-auto animate-fade-in">
      {/* Header */}
      <div className="mb-6 flex items-center justify-between flex-wrap gap-3">
        <div>
          <h2 className="text-2xl font-extrabold text-slate-900 dark:text-slate-100 flex items-center gap-2">
            <Bell size={24} /> Activity Feed
          </h2>
          <p className="text-sm text-slate-500 dark:text-slate-400 mt-1">
            Real-time notifications and activity log
          </p>
        </div>
        <div className="flex items-center gap-2">
          <button
            onClick={() => setUnreadOnly(!unreadOnly)}
            className={`px-3 py-2 text-sm font-medium rounded-xl transition-all ${
              unreadOnly
                ? "bg-brand-50 text-brand-700"
                : "bg-slate-100 dark:bg-slate-700 text-slate-600 dark:text-slate-300"
            }`}
          >
            {unreadOnly ? "Showing Unread" : "Show All"}
          </button>
          <button
            onClick={markAllRead}
            className="px-3 py-2 text-sm font-medium text-slate-600 dark:text-slate-300 bg-slate-100 dark:bg-slate-700 rounded-xl hover:bg-slate-200 dark:hover:bg-slate-600 transition-all"
          >
            Mark All Read
          </button>
        </div>
      </div>

      {error && (
        <div className="bg-red-50 border border-red-200 text-red-700 p-3 rounded-xl text-sm mb-4">
          {error}
        </div>
      )}

      {loading ? (
        <div className="space-y-3">
          {[...Array(5)].map((_, i) => (
            <div key={i} className="card p-4 flex items-center gap-3">
              <div className="w-10 h-10 rounded-full skeleton" />
              <div className="flex-1 space-y-2">
                <div className="h-3 w-1/2 rounded skeleton" />
                <div className="h-3 w-1/4 rounded skeleton" />
              </div>
            </div>
          ))}
        </div>
      ) : notifications.length === 0 ? (
        <div className="card p-16 text-center">
          <BellOff size={40} className="text-slate-300 mx-auto mb-3" />
          <h3 className="text-base font-semibold text-slate-600 dark:text-slate-300">No notifications</h3>
          <p className="text-sm text-slate-400 mt-1">
            {unreadOnly ? "You're all caught up!" : "Activity will appear here as it happens."}
          </p>
        </div>
      ) : (
        <div className="space-y-2">
          {notifications.map((n) => (
            <div
              key={n.id}
              className={`card p-4 flex items-start gap-3 transition-all hover:shadow-md ${
                !n.is_read ? "border-l-4 border-l-brand-400" : ""
              }`}
            >
              <div className="w-10 h-10 rounded-xl bg-slate-100 dark:bg-slate-700 flex items-center justify-center text-lg flex-shrink-0">
                {iconFor(n.type)}
              </div>
              <div className="flex-1 min-w-0">
                <div className="flex items-center gap-2 flex-wrap">
                  <span className="text-sm font-semibold text-slate-800 dark:text-slate-200">{n.title}</span>
                  {!n.is_read && <span className="w-2 h-2 rounded-full bg-brand-500" />}
                </div>
                {n.message && (
                  <p className="text-sm text-slate-600 dark:text-slate-400 mt-0.5">{n.message}</p>
                )}
                <p className="text-xs text-slate-400 mt-1">{new Date(n.created_at).toLocaleString()}</p>
              </div>
              <div className="flex items-center gap-1 flex-shrink-0">
                {!n.is_read && (
                  <button
                    onClick={() => markRead(n.id)}
                    className="p-2 text-slate-400 hover:text-brand-600 hover:bg-brand-50 rounded-lg transition-all"
                    title="Mark as read"
                  >
                    <Check size={16} />
                  </button>
                )}
                {n.related_email_id && (
                  <a
                    href={`/#/emails/${n.related_email_id}`}
                    className="p-2 text-slate-400 hover:text-indigo-600 hover:bg-indigo-50 rounded-lg transition-all"
                    title="View email"
                  >
                    →
                  </a>
                )}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
