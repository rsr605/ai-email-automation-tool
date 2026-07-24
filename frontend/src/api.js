// API client — base URL is relative "/api" in prod (same origin via Caddy),
// or configurable via VITE_API_BASE for local dev.
const BASE = import.meta.env.VITE_API_BASE || "/api";

// ---- Token management ----
const TOKEN_KEY = "mailmind_token";
const USER_KEY = "mailmind_user";

export function getToken() {
  return localStorage.getItem(TOKEN_KEY);
}

export function setToken(token) {
  localStorage.setItem(TOKEN_KEY, token);
}

export function clearToken() {
  localStorage.removeItem(TOKEN_KEY);
  localStorage.removeItem(USER_KEY);
}

export function getStoredUser() {
  try {
    return JSON.parse(localStorage.getItem(USER_KEY));
  } catch {
    return null;
  }
}

export function setStoredUser(user) {
  localStorage.setItem(USER_KEY, JSON.stringify(user));
}

async function request(path, options = {}) {
  const token = getToken();
  const headers = {
    "Content-Type": "application/json",
    ...(options.headers || {}),
  };
  if (token) {
    headers["Authorization"] = `Bearer ${token}`;
  }

  const res = await fetch(`${BASE}${path}`, { ...options, headers });
  if (res.status === 401) {
    clearToken();
    window.location.hash = "#/login";
    throw new Error("Session expired");
  }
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
  // ---- Auth ----
  register: (email, password, name) =>
    request(`/auth/register`, {
      method: "POST",
      body: JSON.stringify({ email, password, name }),
    }),
  login: (email, password) =>
    request(`/auth/login`, {
      method: "POST",
      body: JSON.stringify({ email, password }),
    }),
  getMe: () => request(`/auth/me`),

  // ---- Settings ----
  getSettings: () => request(`/settings`),
  updateSettings: (data) =>
    request(`/settings`, { method: "PATCH", body: JSON.stringify(data) }),
  getConnections: () => request(`/settings/connections`),

  // ---- Emails ----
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

  // ---- AI search ----
  searchEmails: (query, limit = 20) =>
    request(`/emails/search`, {
      method: "POST",
      body: JSON.stringify({ query, limit }),
    }),

  // ---- Replies ----
  listReplies: (emailId) => request(`/replies?email_id=${emailId}`),
  sendReply: (id, body) =>
    request(`/replies/${id}/send`, {
      method: "POST",
      body: JSON.stringify(body ? { body } : {}),
    }),

  // ---- Follow-ups ----
  listFollowUps: (status) => {
    const q = status ? `?status=${status}` : "";
    return request(`/follow-ups${q}`);
  },
  updateFollowUp: (id, data) =>
    request(`/follow-ups/${id}`, { method: "PATCH", body: JSON.stringify(data) }),
  processOverdue: () =>
    request(`/follow-ups/process-overdue`, { method: "POST" }),

  // ---- Analytics ----
  getAnalytics: (days = 30) => request(`/analytics?days=${days}`),

  // ---- Categories ----
  listCategories: () => request(`/categories`),

  // ---- IMAP ----
  imapStatus: () => request(`/imap/status`),
  imapFetch: () => request(`/imap/fetch`, { method: "POST" }),

  // ---- Demo ----
  seedDemo: () => request(`/seed/demo`, { method: "POST" }),

  // ---- Templates ----
  listTemplates: () => request(`/templates`),
  createTemplate: (data) =>
    request(`/templates`, { method: "POST", body: JSON.stringify(data) }),
  updateTemplate: (id, data) =>
    request(`/templates/${id}`, { method: "PATCH", body: JSON.stringify(data) }),
  deleteTemplate: (id) =>
    request(`/templates/${id}`, { method: "DELETE" }),

  // ---- Contacts ----
  listContacts: (q) => {
    const query = q ? `?q=${encodeURIComponent(q)}` : "";
    return request(`/contacts${query}`);
  },
  createContact: (data) =>
    request(`/contacts`, { method: "POST", body: JSON.stringify(data) }),
  updateContact: (id, data) =>
    request(`/contacts/${id}`, { method: "PATCH", body: JSON.stringify(data) }),
  deleteContact: (id) =>
    request(`/contacts/${id}`, { method: "DELETE" }),

  // ---- Notifications ----
  listNotifications: (unreadOnly = false) =>
    request(`/notifications${unreadOnly ? "?unread_only=true" : ""}`),
  getNotificationCount: () => request(`/notifications/count`),
  markNotificationRead: (id) =>
    request(`/notifications/${id}/read`, { method: "POST" }),
  markAllNotificationsRead: () =>
    request(`/notifications/read-all`, { method: "POST" }),

  // ---- Mail Accounts ----
  listMailAccounts: () => request(`/mail-accounts`),
  createMailAccount: (data) =>
    request(`/mail-accounts`, { method: "POST", body: JSON.stringify(data) }),
  updateMailAccount: (id, data) =>
    request(`/mail-accounts/${id}`, { method: "PATCH", body: JSON.stringify(data) }),
  deleteMailAccount: (id) =>
    request(`/mail-accounts/${id}`, { method: "DELETE" }),

  // ---- Automation Rules ----
  listAutomationRules: () => request(`/automation`),
  createAutomationRule: (data) =>
    request(`/automation`, { method: "POST", body: JSON.stringify(data) }),
  updateAutomationRule: (id, data) =>
    request(`/automation/${id}`, { method: "PATCH", body: JSON.stringify(data) }),
  deleteAutomationRule: (id) =>
    request(`/automation/${id}`, { method: "DELETE" }),

  // ---- Webhooks ----
  listWebhooks: () => request(`/webhooks`),
  createWebhook: (data) =>
    request(`/webhooks`, { method: "POST", body: JSON.stringify(data) }),
  updateWebhook: (id, data) =>
    request(`/webhooks/${id}`, { method: "PATCH", body: JSON.stringify(data) }),
  deleteWebhook: (id) =>
    request(`/webhooks/${id}`, { method: "DELETE" }),

  // ---- Email actions (snooze, archive, assign, notes, bulk) ----
  snoozeEmail: (id, hours) =>
    request(`/emails/${id}/snooze`, { method: "POST", body: JSON.stringify({ hours }) }),
  unsnoozeEmail: (id) =>
    request(`/emails/${id}/unsnooze`, { method: "POST" }),
  archiveEmail: (id) =>
    request(`/emails/${id}/archive`, { method: "POST" }),
  unarchiveEmail: (id) =>
    request(`/emails/${id}/unarchive`, { method: "POST" }),
  assignEmail: (id, userId) =>
    request(`/emails/${id}/assign`, { method: "POST", body: JSON.stringify({ user_id: userId }) }),
  listNotes: (emailId) => request(`/emails/${emailId}/notes`),
  addNote: (emailId, body) =>
    request(`/emails/${emailId}/notes`, { method: "POST", body: JSON.stringify({ body }) }),
  deleteNote: (emailId, noteId) =>
    request(`/emails/${emailId}/notes/${noteId}`, { method: "DELETE" }),
  bulkAction: (emailIds, action, value, hours) =>
    request(`/emails/bulk`, { method: "POST", body: JSON.stringify({ email_ids: emailIds, action, value, hours }) }),

  // ---- Reply scheduling ----
  scheduleReply: (replyId, scheduledAt, body) =>
    request(`/replies/${replyId}/schedule`, {
      method: "POST",
      body: JSON.stringify({ scheduled_at: scheduledAt, body }),
    }),

  // ---- Competitive Edge Features ----
  // AI Summary
  summarizeEmail: (id) =>
    request(`/emails/${id}/summarize`, { method: "POST" }),

  // Command Palette search
  commandSearch: (q) =>
    request(`/emails/search/command?q=${encodeURIComponent(q)}`),

  // Undo Send
  undoSend: (replyId) =>
    request(`/replies/${replyId}/undo-send`, { method: "POST" }),

  // Read receipt tracking
  listTracking: () => request(`/replies/tracking`),

  // Tracking pixel URL
  trackingPixelUrl: (trackingId) => `${BASE}/t/${trackingId}.gif`,

  // Read receipt tracking status for a reply
  getTrackingStatus: (replyId) =>
    request(`/replies/${replyId}/tracking`),

  // Thread view — get all emails in a thread
  getEmails: (params = {}) => {
    const q = new URLSearchParams();
    Object.entries(params).forEach(([k, v]) => {
      if (v !== undefined && v !== null && v !== "") q.set(k, v);
    });
    return request(`/emails?${q.toString()}`);
  },

  // ---- Ghostwriter ----
  ghostwrite: (emailId, tone = "professional") =>
    request(`/emails/${emailId}/ghostwrite`, { method: "POST", body: JSON.stringify({ tone }) }),

  regenerateVoice: (emailId) =>
    request(`/emails/${emailId}/regenerate-voice`, { method: "POST" }),

  // ---- Email Coach ----
  coachReply: (replyId) =>
    request(`/replies/${replyId}/coach`, { method: "POST" }),

  // ---- Priority Score ----
  getPriority: (emailId) =>
    request(`/emails/${emailId}/priority`),

  // ---- Conversational Chat ----
  chat: (query) =>
    request(`/chat`, { method: "POST", body: JSON.stringify({ query }) }),

  // ---- Velocity Metrics ----
  getVelocity: () =>
    request(`/analytics/velocity`),

  // ---- Snippets ----
  listSnippets: () => request(`/snippets`),
  createSnippet: (data) => request(`/snippets`, { method: "POST", body: JSON.stringify(data) }),
  updateSnippet: (id, data) => request(`/snippets/${id}`, { method: "PUT", body: JSON.stringify(data) }),
  deleteSnippet: (id) => request(`/snippets/${id}`, { method: "DELETE" }),
  useSnippet: (id, context = {}) => request(`/snippets/${id}/use`, { method: "POST", body: JSON.stringify({ context }) }),

  // ---- Email Sequences ----
  listSequences: () => request(`/sequences`),
  createSequence: (data) => request(`/sequences`, { method: "POST", body: JSON.stringify(data) }),
  updateSequence: (id, data) => request(`/sequences/${id}`, { method: "PUT", body: JSON.stringify(data) }),
  deleteSequence: (id) => request(`/sequences/${id}`, { method: "DELETE" }),
  enrollContact: (seqId, email, name = null) =>
    request(`/sequences/${seqId}/enroll`, { method: "POST", body: JSON.stringify({ contact_email: email, contact_name: name }) }),
  listEnrollments: (seqId) => request(`/sequences/${seqId}/enrollments`),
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

export const SENTIMENT_STYLES = {
  positive: "bg-green-50 text-green-700 border border-green-200",
  neutral: "bg-slate-50 text-slate-600 border border-slate-200",
  negative: "bg-orange-50 text-orange-700 border border-orange-200",
  angry: "bg-red-50 text-red-700 border border-red-200",
  unanalyzed: "bg-gray-50 text-gray-500 border border-gray-200",
};

export const SENTIMENT_ICONS = {
  positive: "😊",
  neutral: "😐",
  negative: "😕",
  angry: "😠",
  unanalyzed: "—",
};

export const INTENT_STYLES = {
  request_meeting: "bg-indigo-50 text-indigo-700",
  request_info: "bg-blue-50 text-blue-700",
  request_payment: "bg-green-50 text-green-700",
  request_action: "bg-orange-50 text-orange-700",
  file_complaint: "bg-red-50 text-red-700",
  provide_info: "bg-cyan-50 text-cyan-700",
  send_document: "bg-purple-50 text-purple-700",
  confirm_agreement: "bg-emerald-50 text-emerald-700",
  follow_up: "bg-amber-50 text-amber-700",
  introduction: "bg-pink-50 text-pink-700",
  newsletter: "bg-slate-50 text-slate-600",
  notification: "bg-yellow-50 text-yellow-700",
  other: "bg-gray-50 text-gray-600",
};

export const INTENT_LABELS = {
  request_meeting: "📅 Meeting",
  request_info: "❓ Need Info",
  request_payment: "💰 Payment",
  request_action: "⚡ Action Needed",
  file_complaint: "⚠️ Complaint",
  provide_info: "📋 Info",
  send_document: "📎 Document",
  confirm_agreement: "✅ Confirmed",
  follow_up: "🔁 Follow-up",
  introduction: "👋 Intro",
  newsletter: "📰 Newsletter",
  notification: "🔔 Notification",
  other: "💬 Other",
};
