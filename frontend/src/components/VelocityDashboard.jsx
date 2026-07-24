import { useEffect, useState } from "react";
import { api } from "../api";
import { Zap, Clock, Flame, CheckCircle, TrendingUp, Timer } from "lucide-react";

export default function VelocityDashboard() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.getVelocity()
      .then(setData)
      .catch(() => {})
      .finally(() => setLoading(false));
  }, []);

  if (loading) {
    return <div className="grid grid-cols-2 md:grid-cols-4 gap-3">{[...Array(4)].map((_, i) => <div key={i} className="card p-4 skeleton h-24" />)}</div>;
  }
  if (!data) return null;

  const fmtTime = (mins) => {
    if (!mins) return "—";
    if (mins < 60) return `${Math.round(mins)}m`;
    const h = Math.floor(mins / 60);
    const m = Math.round(mins % 60);
    return m ? `${h}h ${m}m` : `${h}h`;
  };

  const cards = [
    { icon: CheckCircle, label: "Processed Today", value: data.processed_today, color: "text-green-600 bg-green-50" },
    { icon: Clock, label: "Avg Response", value: fmtTime(data.avg_response_minutes), color: "text-blue-600 bg-blue-50" },
    { icon: Flame, label: "Day Streak", value: data.streak_days, color: "text-orange-600 bg-orange-50" },
    { icon: Timer, label: "Time Saved", value: fmtTime(data.time_saved_minutes), color: "text-purple-600 bg-purple-50" },
  ];

  return (
    <div className="space-y-4">
      {/* Velocity Cards */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
        {cards.map((c) => (
          <div key={c.label} className="card p-4 flex items-center gap-3">
            <div className={`w-10 h-10 rounded-xl flex items-center justify-center ${c.color}`}>
              <c.icon size={20} />
            </div>
            <div>
              <div className="text-2xl font-extrabold text-slate-800 dark:text-slate-100">{c.value}</div>
              <div className="text-xs text-slate-500 dark:text-slate-400">{c.label}</div>
            </div>
          </div>
        ))}
      </div>

      {/* Inbox Zero Status */}
      <div className={`card p-4 flex items-center justify-between ${data.inbox_zero ? "bg-green-50 dark:bg-green-900/20 border-green-200" : ""}`}>
        <div className="flex items-center gap-3">
          <div className={`w-10 h-10 rounded-xl flex items-center justify-center ${data.inbox_zero ? "bg-green-100 text-green-600" : "bg-slate-100 text-slate-400"}`}>
            <Zap size={20} />
          </div>
          <div>
            <div className="font-semibold text-slate-800 dark:text-slate-200">
              {data.inbox_zero ? "🎉 Inbox Zero Achieved!" : `${data.pending_count} emails pending`}
            </div>
            <div className="text-xs text-slate-500 dark:text-slate-400">
              {data.inbox_zero ? "You're all caught up — great work!" : "Keep going to reach inbox zero"}
            </div>
          </div>
        </div>
      </div>

      {/* Priority Distribution */}
      {data.pending_count > 0 && (
        <div className="card p-4">
          <h4 className="text-sm font-semibold text-slate-600 dark:text-slate-300 mb-3 flex items-center gap-2">
            <TrendingUp size={16} /> Priority Breakdown
          </h4>
          <div className="flex gap-2 flex-wrap">
            {Object.entries(data.priority_buckets).map(([level, count]) => {
              const colors = {
                critical: "bg-red-50 text-red-700 border-red-200",
                high: "bg-orange-50 text-orange-700 border-orange-200",
                medium: "bg-yellow-50 text-yellow-700 border-yellow-200",
                low: "bg-slate-50 text-slate-600 border-slate-200",
              };
              return (
                <div key={level} className={`px-3 py-2 rounded-lg border text-sm font-medium ${colors[level]}`}>
                  {count} {level}
                </div>
              );
            })}
          </div>
        </div>
      )}

      {/* AI Stats */}
      <div className="grid grid-cols-2 gap-3">
        <div className="card p-4">
          <div className="text-xs text-slate-500 dark:text-slate-400">AI Replies Used (7d)</div>
          <div className="text-2xl font-bold text-brand-600">{data.ai_replies_used}</div>
        </div>
        <div className="card p-4">
          <div className="text-xs text-slate-500 dark:text-slate-400">Auto-Drafts Generated (7d)</div>
          <div className="text-2xl font-bold text-indigo-600">{data.auto_drafts_generated}</div>
        </div>
      </div>
    </div>
  );
}
