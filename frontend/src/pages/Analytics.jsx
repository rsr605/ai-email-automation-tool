import { useEffect, useState } from "react";
import {
  BarChart,
  Bar,
  PieChart,
  Pie,
  Cell,
  LineChart,
  Line,
  Area,
  AreaChart,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  Legend,
  CartesianGrid,
} from "recharts";
import { BarChart3, Clock, CheckCircle, Mail, TrendingUp, Zap } from "lucide-react";
import { api, CATEGORY_STYLES } from "../api";
import VelocityDashboard from "../components/VelocityDashboard";

const CATEGORY_COLORS = {
  work: "#6366f1",
  personal: "#ec4899",
  billing: "#10b981",
  support: "#f59e0b",
  marketing: "#a855f7",
  social: "#06b6d4",
  security: "#ef4444",
  other: "#6b7280",
  uncategorized: "#d1d5db",
};

function StatCard({ icon: Icon, label, value, sub, gradient }) {
  return (
    <div className="card p-5 hover:shadow-glow transition-shadow">
      <div className="flex items-center justify-between mb-3">
        <span className="text-xs font-bold text-slate-500 uppercase tracking-wide">{label}</span>
        <div className={`w-9 h-9 rounded-xl flex items-center justify-center text-white bg-gradient-to-br ${gradient} shadow-sm`}>
          <Icon size={16} />
        </div>
      </div>
      <div className="text-3xl font-extrabold text-slate-900 tracking-tight">{value}</div>
      {sub && <div className="text-xs text-slate-500 mt-1 font-medium">{sub}</div>}
    </div>
  );
}

function formatHours(h) {
  if (h === null || h === undefined) return "—";
  if (h < 1) return `${Math.round(h * 60)}m`;
  if (h < 48) return `${h.toFixed(1)}h`;
  return `${(h / 24).toFixed(1)}d`;
}

function ChartCard({ title, subtitle, children }) {
  return (
    <div className="card p-5">
      <h3 className="text-sm font-bold text-slate-700">{title}</h3>
      {subtitle && <p className="text-xs text-slate-400 mb-3">{subtitle}</p>}
      <div className={subtitle ? "" : "mt-3"}>{children}</div>
    </div>
  );
}

function NoData() {
  return <div className="text-center text-slate-400 py-12 text-sm">No data yet</div>;
}

export default function Analytics() {
  const [data, setData] = useState(null);
  const [days, setDays] = useState(30);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    setLoading(true);
    api
      .getAnalytics(days)
      .then(setData)
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false));
  }, [days]);

  if (loading)
    return (
      <div className="p-8 max-w-7xl mx-auto space-y-4">
        <div className="h-16 skeleton rounded-2xl" />
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          {[...Array(4)].map((_, i) => (
            <div key={i} className="card p-5 space-y-3">
              <div className="h-3 w-1/2 skeleton rounded" />
              <div className="h-8 w-2/3 skeleton rounded" />
            </div>
          ))}
        </div>
      </div>
    );
  if (error)
    return (
      <div className="p-8 max-w-7xl mx-auto">
        <div className="bg-red-50 border border-red-200 text-red-700 p-3 rounded-xl text-sm">{error}</div>
      </div>
    );
  if (!data) return null;

  const categoryData = Object.entries(data.by_category).map(([name, count]) => ({
    name,
    count,
    fill: CATEGORY_COLORS[name] || CATEGORY_COLORS.other,
  }));
  const urgencyData = Object.entries(data.by_urgency).map(([name, count]) => ({ name, count }));
  const sentimentData = Object.entries(data.by_sentiment || {}).map(([name, count]) => ({ name, count }));
  const volumeData = data.volume_trend.map((v) => ({ ...v }));
  const respTrendData = data.response_time_trend.map((v) => ({ ...v }));

  const SENTIMENT_COLORS = {
    positive: "#10b981",
    neutral: "#94a3b8",
    negative: "#f97316",
    angry: "#ef4444",
    unanalyzed: "#d1d5db",
  };

  return (
    <div className="p-8 max-w-7xl mx-auto animate-fade-in">
      {/* Hero header */}
      <div className="flex items-center justify-between mb-6">
        <div className="relative overflow-hidden rounded-3xl bg-gradient-to-br from-emerald-500 to-teal-600 p-6 text-white shadow-lg flex-1 mr-4">
          <div className="absolute -right-6 -top-6 w-32 h-32 bg-white/10 rounded-full blur-2xl" />
          <div className="relative">
            <h2 className="text-2xl font-extrabold flex items-center gap-2">
              <BarChart3 size={26} /> Response Analytics
            </h2>
            <p className="text-sm text-white/80 mt-1">Performance over the last {days} days</p>
          </div>
        </div>
        <select
          value={days}
          onChange={(e) => setDays(Number(e.target.value))}
          className="px-3 py-2.5 bg-white border border-slate-200 rounded-xl text-sm font-medium shadow-soft outline-none focus:ring-2 focus:ring-emerald-400 transition-all"
        >
          <option value={7}>Last 7 days</option>
          <option value={30}>Last 30 days</option>
          <option value={90}>Last 90 days</option>
        </select>
      </div>

      {/* Velocity Dashboard */}
      <div className="mb-6">
        <VelocityDashboard />
      </div>

      {/* Stat cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 mb-6">
        <StatCard icon={Mail} label="Total emails" value={data.total_emails} gradient="from-indigo-500 to-violet-500" />
        <StatCard
          icon={CheckCircle}
          label="Resolution rate"
          value={`${(data.resolution_rate * 100).toFixed(0)}%`}
          sub={`${data.responded_count} of ${data.total_emails} responded`}
          gradient="from-emerald-500 to-teal-500"
        />
        <StatCard
          icon={Clock}
          label="Avg response"
          value={formatHours(data.average_response_hours)}
          sub={`median ${formatHours(data.median_response_hours)}`}
          gradient="from-amber-500 to-orange-500"
        />
        <StatCard
          icon={Zap}
          label="p90 response"
          value={formatHours(data.p90_response_hours)}
          sub={`${data.pending_count} pending`}
          gradient="from-rose-500 to-pink-500"
        />
      </div>

      {/* Trend charts */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4 mb-4">
        <ChartCard title="Email Volume Trend">
          {volumeData.length === 0 ? (
            <NoData />
          ) : (
            <ResponsiveContainer width="100%" height={240}>
              <AreaChart data={volumeData}>
                <defs>
                  <linearGradient id="volGrad" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#6366f1" stopOpacity={0.3} />
                    <stop offset="95%" stopColor="#6366f1" stopOpacity={0} />
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" vertical={false} />
                <XAxis dataKey="date" tick={{ fontSize: 11, fill: "#94a3b8" }} axisLine={false} tickLine={false} />
                <YAxis allowDecimals={false} tick={{ fontSize: 11, fill: "#94a3b8" }} axisLine={false} tickLine={false} />
                <Tooltip
                  contentStyle={{
                    borderRadius: 12,
                    border: "1px solid #e2e8f0",
                    boxShadow: "0 4px 16px rgba(0,0,0,0.08)",
                  }}
                />
                <Area type="monotone" dataKey="count" stroke="#6366f1" strokeWidth={2.5} fill="url(#volGrad)" />
              </AreaChart>
            </ResponsiveContainer>
          )}
        </ChartCard>

        <ChartCard title="Response Time Trend" subtitle="Hours from received → responded">
          {respTrendData.length === 0 ? (
            <NoData />
          ) : (
            <ResponsiveContainer width="100%" height={240}>
              <LineChart data={respTrendData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" vertical={false} />
                <XAxis dataKey="date" tick={{ fontSize: 11, fill: "#94a3b8" }} axisLine={false} tickLine={false} />
                <YAxis tick={{ fontSize: 11, fill: "#94a3b8" }} axisLine={false} tickLine={false} />
                <Tooltip
                  contentStyle={{
                    borderRadius: 12,
                    border: "1px solid #e2e8f0",
                    boxShadow: "0 4px 16px rgba(0,0,0,0.08)",
                  }}
                />
                <Line
                  type="monotone"
                  dataKey="avg_hours"
                  stroke="#10b981"
                  strokeWidth={2.5}
                  dot={{ r: 3, fill: "#10b981" }}
                  activeDot={{ r: 5 }}
                />
              </LineChart>
            </ResponsiveContainer>
          )}
        </ChartCard>
      </div>

      {/* Breakdown charts */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <ChartCard title="By Category">
          {categoryData.length === 0 ? (
            <NoData />
          ) : (
            <ResponsiveContainer width="100%" height={260}>
              <BarChart data={categoryData} layout="vertical">
                <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" horizontal={false} />
                <XAxis type="number" allowDecimals={false} tick={{ fontSize: 11, fill: "#94a3b8" }} axisLine={false} tickLine={false} />
                <YAxis
                  type="category"
                  dataKey="name"
                  width={90}
                  tick={{ fontSize: 11, fill: "#64748b" }}
                  axisLine={false}
                  tickLine={false}
                />
                <Tooltip
                  contentStyle={{
                    borderRadius: 12,
                    border: "1px solid #e2e8f0",
                    boxShadow: "0 4px 16px rgba(0,0,0,0.08)",
                  }}
                  cursor={{ fill: "#f8fafc" }}
                />
                <Bar dataKey="count" radius={[0, 6, 6, 0]}>
                  {categoryData.map((entry, idx) => (
                    <Cell key={idx} fill={entry.fill} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          )}
        </ChartCard>

        <ChartCard title="By Urgency">
          {urgencyData.length === 0 ? (
            <NoData />
          ) : (
            <ResponsiveContainer width="100%" height={260}>
              <PieChart>
                <Pie
                  data={urgencyData}
                  dataKey="count"
                  nameKey="name"
                  cx="50%"
                  cy="50%"
                  outerRadius={90}
                  innerRadius={45}
                  paddingAngle={3}
                  label={(entry) => `${entry.name}: ${entry.count}`}
                  labelLine={false}
                >
                  {urgencyData.map((entry, idx) => (
                    <Cell
                      key={idx}
                      fill={
                        entry.name === "urgent"
                          ? "#ef4444"
                          : entry.name === "high"
                          ? "#f97316"
                          : entry.name === "normal"
                          ? "#3b82f6"
                          : "#9ca3af"
                      }
                    />
                  ))}
                </Pie>
                <Tooltip
                  contentStyle={{
                    borderRadius: 12,
                    border: "1px solid #e2e8f0",
                    boxShadow: "0 4px 16px rgba(0,0,0,0.08)",
                  }}
                />
              </PieChart>
            </ResponsiveContainer>
          )}
        </ChartCard>
      </div>

      {/* Sentiment breakdown */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4 mt-4">
        <ChartCard title="Sentiment Breakdown" subtitle="AI-detected emotional tone of emails">
          {sentimentData.length === 0 ? (
            <NoData />
          ) : (
            <ResponsiveContainer width="100%" height={260}>
              <BarChart data={sentimentData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" vertical={false} />
                <XAxis dataKey="name" tick={{ fontSize: 11, fill: "#94a3b8" }} axisLine={false} tickLine={false} />
                <YAxis allowDecimals={false} tick={{ fontSize: 11, fill: "#94a3b8" }} axisLine={false} tickLine={false} />
                <Tooltip
                  contentStyle={{
                    borderRadius: 12,
                    border: "1px solid #e2e8f0",
                    boxShadow: "0 4px 16px rgba(0,0,0,0.08)",
                  }}
                  cursor={{ fill: "#f8fafc" }}
                />
                <Bar dataKey="count" radius={[6, 6, 0, 0]}>
                  {sentimentData.map((entry, idx) => (
                    <Cell key={idx} fill={SENTIMENT_COLORS[entry.name] || "#d1d5db"} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          )}
        </ChartCard>

        <ChartCard title="Status Distribution">
          <div className="space-y-3 mt-2">
            {Object.entries(data.by_status || {}).map(([status, count]) => {
              const pct = data.total_emails > 0 ? ((count / data.total_emails) * 100).toFixed(0) : 0;
              return (
                <div key={status}>
                  <div className="flex items-center justify-between mb-1">
                    <span className="text-xs font-medium capitalize text-slate-600">{status}</span>
                    <span className="text-xs text-slate-400">{count} ({pct}%)</span>
                  </div>
                  <div className="w-full h-2.5 bg-slate-100 rounded-full overflow-hidden">
                    <div
                      className={`h-full rounded-full ${
                        status === "responded" ? "bg-green-500" :
                        status === "analyzed" ? "bg-blue-500" :
                        status === "pending" ? "bg-amber-500" :
                        "bg-slate-400"
                      }`}
                      style={{ width: `${pct}%` }}
                    />
                  </div>
                </div>
              );
            })}
          </div>
        </ChartCard>
      </div>
    </div>
  );
}
