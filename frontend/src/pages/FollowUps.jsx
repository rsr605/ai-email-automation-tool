import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { Clock, CheckCircle, XCircle, RefreshCw } from "lucide-react";
import { api, FOLLOWUP_STATUS_STYLES } from "../api";
import Avatar from "../components/Avatar";

function formatDate(d) {
  return new Date(d).toLocaleString(undefined, { dateStyle: "medium", timeStyle: "short" });
}

export default function FollowUps() {
  const [items, setItems] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [filter, setFilter] = useState("");
  const [updatingId, setUpdatingId] = useState(null);

  function load() {
    setLoading(true);
    api
      .listFollowUps(filter)
      .then(setItems)
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false));
  }

  useEffect(load, [filter]);

  function updateStatus(fu, status) {
    setUpdatingId(fu.id);
    api
      .updateFollowUp(fu.id, { status })
      .then(load)
      .catch((e) => setError(e.message))
      .finally(() => setUpdatingId(null));
  }

  function processOverdue() {
    api
      .processOverdue()
      .then(load)
      .catch((e) => setError(e.message));
  }

  return (
    <div className="p-8 max-w-5xl mx-auto animate-fade-in">
      {/* Hero header */}
      <div className="flex items-center justify-between mb-6">
        <div className="relative overflow-hidden rounded-3xl bg-gradient-to-br from-amber-400 to-orange-500 p-6 text-white shadow-lg flex-1 mr-4">
          <div className="absolute -right-6 -top-6 w-32 h-32 bg-white/10 rounded-full blur-2xl" />
          <div className="relative">
            <h2 className="text-2xl font-extrabold flex items-center gap-2">
              <Clock size={26} /> Follow-ups
            </h2>
            <p className="text-sm text-white/80 mt-1">Auto-tracked emails awaiting your reply</p>
          </div>
        </div>
        <button
          onClick={processOverdue}
          className="inline-flex items-center gap-2 px-4 py-2.5 text-sm font-semibold text-amber-700 bg-amber-50 rounded-xl hover:bg-amber-100 transition-all whitespace-nowrap"
        >
          <RefreshCw size={16} /> Check overdue
        </button>
      </div>

      {/* Filter tabs */}
      <div className="flex gap-1 mb-4 bg-white p-1 rounded-xl border border-slate-200 w-fit shadow-soft">
        {[
          { label: "Active", value: "" },
          { label: "Pending", value: "pending" },
          { label: "Overdue", value: "overdue" },
          { label: "Done", value: "done" },
        ].map((t) => (
          <button
            key={t.value}
            onClick={() => setFilter(t.value)}
            className={`px-3.5 py-1.5 text-sm font-semibold rounded-lg transition-all ${
              filter === t.value
                ? "bg-brand-gradient text-white shadow-sm"
                : "text-slate-600 hover:bg-slate-100"
            }`}
          >
            {t.label}
          </button>
        ))}
      </div>

      {error && (
        <div className="bg-red-50 border border-red-200 text-red-700 p-3 rounded-xl text-sm mb-4">
          {error}
        </div>
      )}

      {loading ? (
        <div className="card divide-y divide-slate-100">
          {[...Array(4)].map((_, i) => (
            <div key={i} className="px-4 py-3 flex items-center gap-4">
              <div className="w-9 h-9 rounded-full skeleton" />
              <div className="flex-1 space-y-2">
                <div className="h-3 w-2/5 rounded skeleton" />
                <div className="h-3 w-1/4 rounded skeleton" />
              </div>
            </div>
          ))}
        </div>
      ) : items.length === 0 ? (
        <div className="card p-16 text-center">
          <div className="w-16 h-16 mx-auto rounded-2xl bg-emerald-50 flex items-center justify-center mb-4">
            <CheckCircle size={28} className="text-emerald-500" />
          </div>
          <h3 className="text-base font-semibold text-slate-700">All caught up! 🎉</h3>
          <p className="text-sm text-slate-500 mt-1">No follow-ups in this view.</p>
        </div>
      ) : (
        <div className="card divide-y divide-slate-100 overflow-hidden">
          {items.map((fu) => {
            const email = fu.email || { id: fu.email_id, subject: "(email)", sender: "" };
            const overdue = fu.status === "overdue";
            return (
              <div key={fu.id} className="px-4 py-3 flex items-center gap-3 hover:bg-brand-50/40 transition-all group">
                <Avatar sender={email.sender || ""} />
                <div className="flex-1 min-w-0">
                  <Link
                    to={`/emails/${fu.email_id}`}
                    className="font-semibold text-slate-900 hover:text-brand-700 truncate block transition-colors"
                  >
                    {email.subject || `(email #${fu.email_id})`}
                  </Link>
                  <div className="text-xs text-slate-500 mt-0.5 flex items-center gap-1">
                    <Clock size={11} className={overdue ? "text-red-500" : "text-slate-400"} />
                    Due {formatDate(fu.due_at)}
                    {fu.notes && ` — ${fu.notes}`}
                  </div>
                </div>
                <span
                  className={`badge ${FOLLOWUP_STATUS_STYLES[fu.status] || "bg-slate-100 text-slate-600"}`}
                >
                  {fu.status}
                </span>
                {fu.status === "pending" || fu.status === "overdue" ? (
                  <div className="flex gap-1">
                    <button
                      onClick={() => updateStatus(fu, "done")}
                      disabled={updatingId === fu.id}
                      title="Mark done"
                      className="p-1.5 text-emerald-600 hover:bg-emerald-50 rounded-lg transition-colors"
                    >
                      <CheckCircle size={16} />
                    </button>
                    <button
                      onClick={() => updateStatus(fu, "cancelled")}
                      disabled={updatingId === fu.id}
                      title="Cancel"
                      className="p-1.5 text-slate-400 hover:bg-slate-100 rounded-lg transition-colors"
                    >
                      <XCircle size={16} />
                    </button>
                  </div>
                ) : null}
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
