import { useState, useEffect, useRef } from "react";
import { api } from "../api";

export default function NotificationBell({ token }) {
  const [unread, setUnread] = useState(0);
  const [notifications, setNotifications] = useState([]);
  const [open, setOpen] = useState(false);
  const ref = useRef(null);

  useEffect(() => {
    if (!token) return;
    let poll;
    const fetchCount = async () => {
      try {
        const data = await api.getNotificationCount();
        setUnread(data.unread);
      } catch {}
    };
    fetchCount();
    poll = setInterval(fetchCount, 60000); // poll every 60s
    return () => clearInterval(poll);
  }, [token]);

  useEffect(() => {
    if (!open) return;
    const fetchNotifs = async () => {
      try {
        const data = await api.listNotifications();
        setNotifications(data);
      } catch {}
    };
    fetchNotifs();
  }, [open]);

  useEffect(() => {
    const handler = (e) => {
      if (ref.current && !ref.current.contains(e.target)) setOpen(false);
    };
    document.addEventListener("mousedown", handler);
    return () => document.removeEventListener("mousedown", handler);
  }, []);

  const markAllRead = async () => {
    try {
      await api.markAllNotificationsRead();
      setUnread(0);
      setNotifications((n) => n.map((x) => ({ ...x, is_read: true })));
    } catch {}
  };

  const markOneRead = async (id) => {
    try {
      await api.markNotificationRead(id);
      setUnread((u) => Math.max(0, u - 1));
      setNotifications((n) => n.map((x) => (x.id === id ? { ...x, is_read: true } : x)));
    } catch {}
  };

  return (
    <div className="relative" ref={ref}>
      <button
        onClick={() => setOpen(!open)}
        className="relative p-2 rounded-lg hover:bg-slate-100 dark:hover:bg-slate-700 transition-colors"
        title="Notifications"
      >
        <span className="text-xl">🔔</span>
        {unread > 0 && (
          <span className="absolute -top-0.5 -right-0.5 bg-red-500 text-white text-xs font-bold rounded-full w-5 h-5 flex items-center justify-center">
            {unread > 9 ? "9+" : unread}
          </span>
        )}
      </button>
      {open && (
        <div className="absolute right-0 mt-2 w-80 max-h-96 overflow-y-auto bg-white dark:bg-slate-800 rounded-xl shadow-xl border border-slate-200 dark:border-slate-700 z-50">
          <div className="flex items-center justify-between px-4 py-3 border-b border-slate-100 dark:border-slate-700">
            <span className="font-semibold text-slate-800 dark:text-slate-100">Notifications</span>
            {unread > 0 && (
              <button onClick={markAllRead} className="text-xs text-indigo-600 hover:text-indigo-800 dark:text-indigo-400">
                Mark all read
              </button>
            )}
          </div>
          {notifications.length === 0 ? (
            <div className="px-4 py-8 text-center text-slate-400 text-sm">No notifications</div>
          ) : (
            notifications.map((n) => (
              <div
                key={n.id}
                className={`px-4 py-3 border-b border-slate-50 dark:border-slate-700/50 hover:bg-slate-50 dark:hover:bg-slate-700/50 cursor-pointer ${!n.is_read ? "bg-indigo-50/50 dark:bg-indigo-900/20" : ""}`}
                onClick={() => !n.is_read && markOneRead(n.id)}
              >
                <div className="flex items-start gap-2">
                  {!n.is_read && <span className="w-2 h-2 rounded-full bg-indigo-500 mt-1.5 flex-shrink-0" />}
                  <div className="flex-1 min-w-0">
                    <p className="text-sm font-medium text-slate-800 dark:text-slate-100">{n.title}</p>
                    <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">{n.message}</p>
                    <p className="text-xs text-slate-400 mt-1">
                      {new Date(n.created_at).toLocaleString()}
                    </p>
                  </div>
                </div>
              </div>
            ))
          )}
        </div>
      )}
    </div>
  );
}
