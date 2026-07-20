// API client — base URL is relative "/api" in prod (same origin via Caddy),
// or configurable via VITE_API_BASE for local dev.
const BASE = import.meta.env.VITE_API_BASE || "/api";

async function request(path, options = {}) {
  const res = await fetch(`${BASE}${path}`, {
    headers: { "Content-Type": "application/json", ...(options.headers || {}) },
    ...options,
  });
  if (!res.ok) {
    let detail;
    try {
      detail = await res.json();
    } catch {
      detail = { detail: await res.text() };
    }
    const err = new Error(detail.detail || `Request failed: ${res.status}`);
    err.status = res.status;
    err.body = detail;
    throw err;
  }
  if (res.status === 204) return null;
  return res.json();
}

export const api = {
  // Emails
  listEmails: (params = {}) => {
    const q = new URLSearchParams();
    Object.entries(params).forEach(([k, v]) => {
      if (v !== undefined && v !== null && v !== "") q.set(k, v);
    });
    return request(`/emails?${q.toString()}`);
  },
  getEmail: (id) => request(`/emails/${id}`),
  createEmail: (data) =>
    request(`/emails`, { method: "POST", body: JSON.stringify(data) }),
  analyzeEmail: (id) =>
    request(`/emails/${id}/analyze`, { method: "POST" }),

  // AI search
  searchEmails: (query, limit = 20) =>
    request(`/emails/search`, {
      method: "POST",
      body: JSON.stringify({ query, limit }),
    }),

  // Replies
  listReplies: (emailId) => request(`/replies?email_id=${emailId}`),
  sendReply: (id) =>
    request(`/replies/${id}/send`, { method: "POST" }),

  // Follow-ups
  listFollowUps: (status) => {
    const q = status ? `?status=${status}` : "";
    return request(`/follow-ups${q}`);
  },
  updateFollowUp: (id, data) =>
    request(`/follow-ups/${id}`, { method: "PATCH", body: JSON.stringify(data) }),
  processOverdue: () =>
    request(`/follow-ups/process-overdue`, { method: "POST" }),

  // Analytics
  getAnalytics: (days = 30) => request(`/analytics?days=${days}`),

  // Categories
  listCategories: () => request(`/categories`),

  // IMAP
  imapStatus: () => request(`/imap/status`),
  imapFetch: () => request(`/imap/fetch`, { method: "POST" }),

  // Demo
  seedDemo: () => request(`/seed/demo`, { method: "POST" }),
};

// ---- Shared style tokens ----
export const URGENCY_STYLES = {
  urgent: "bg-red-50 text-red-700 border border-red-200",
  high: "bg-orange-50 text-orange-700 border border-orange-200",
  normal: "bg-blue-50 text-blue-700 border border-blue-200",
  low: "bg-slate-100 text-slate-600 border border-slate-200",
};

export const CATEGORY_STYLES = {
  work: "bg-indigo-50 text-indigo-700",
  personal: "bg-pink-50 text-pink-700",
  billing: "bg-emerald-50 text-emerald-700",
  support: "bg-amber-50 text-amber-700",
  marketing: "bg-purple-50 text-purple-700",
  social: "bg-cyan-50 text-cyan-700",
  security: "bg-red-50 text-red-700",
  other: "bg-slate-100 text-slate-600",
};

export const STATUS_STYLES = {
  pending: "bg-gray-100 text-gray-700",
  analyzed: "bg-blue-100 text-blue-800",
  responded: "bg-green-100 text-green-800",
  closed: "bg-slate-200 text-slate-800",
};

export const FOLLOWUP_STATUS_STYLES = {
  pending: "bg-blue-100 text-blue-800",
  sent: "bg-gray-100 text-gray-700",
  done: "bg-green-100 text-green-800",
  overdue: "bg-red-100 text-red-800",
  cancelled: "bg-gray-100 text-gray-500 line-through",
};
