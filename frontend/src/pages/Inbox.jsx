import { useEffect, useState } from "react";
import { RefreshCw, Inbox as InboxIcon, Mail, Search, Sparkles, Filter, Tag, Calendar } from "lucide-react";
import { Link } from "react-router-dom";
import { api } from "../api";
import { UrgencyBadge, CategoryBadge, StatusBadge, AIBadge } from "../components/Badges";
import Avatar from "../components/Avatar";
import AISearchBar from "../components/AISearchBar";
import SentimentBadge from "../components/SentimentBadge";
import IntentBadge from "../components/IntentBadge";
import PriorityBadge from "../components/PriorityBadge";
import BulkActionBar from "../components/BulkActionBar";

const PAGE_SIZE = 15;

function timeAgo(dateStr) {
  const d = new Date(dateStr);
  const diffMs = Date.now() - d.getTime();
  const mins = Math.floor(diffMs / 60000);
  if (mins < 60) return `${mins}m ago`;
  const hours = Math.floor(mins / 60);
  if (hours < 24) return `${hours}h ago`;
  const days = Math.floor(hours / 24);
  return `${days}d ago`;
}

export default function Inbox() {
  const [emails, setEmails] = useState([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [filters, setFilters] = useState({ category: "", urgency: "", status: "", q: "", include_archived: false });
  const [categories, setCategories] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [analyzing, setAnalyzing] = useState(null);
  const [selected, setSelected] = useState(new Set());

  // AI search state
  const [aiSearch, setAiSearch] = useState(null);
  const [searchLoading, setSearchLoading] = useState(false);

  useEffect(() => {
    api.listCategories().then(setCategories).catch(() => {});
  }, []);

  useEffect(() => {
    if (aiSearch) return;
    setLoading(true);
    setError(null);
    api
      .listEmails({ ...filters, page, size: PAGE_SIZE })
      .then((data) => {
        setEmails(data.items);
        setTotal(data.total);
      })
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false));
  }, [filters, page, aiSearch]);

  function analyzeAll() {
    const target = emails.find((e) => e.status === "pending");
    if (!target) return;
    setAnalyzing(target.id);
    api
      .analyzeEmail(target.id)
      .then(() => api.listEmails({ ...filters, page, size: PAGE_SIZE }))
      .then((data) => {
        setEmails(data.items);
        setTotal(data.total);
      })
      .catch((e) => setError(e.message))
      .finally(() => setAnalyzing(null));
  }

  function runAISearch(query) {
    setSearchLoading(true);
    setError(null);
    api
      .searchEmails(query)
      .then((data) => setAiSearch(data))
      .catch((e) => setError(e.message))
      .finally(() => setSearchLoading(false));
  }

  function clearAISearch() {
    setAiSearch(null);
  }

  function updateFilter(key, value) {
    setFilters((f) => ({ ...f, [key]: value }));
    setPage(1);
  }

  function toggleSelect(id) {
    setSelected((prev) => {
      const next = new Set(prev);
      if (next.has(id)) next.delete(id);
      else next.add(id);
      return next;
    });
  }

  function toggleSelectAll() {
    setSelected((prev) => {
      if (prev.size === displayEmails.length) return new Set();
      return new Set(displayEmails.map((e) => e.id));
    });
  }

  async function handleBulkAction(action, value, hours) {
    try {
      await api.bulkAction([...selected], action, value, hours);
      setSelected(new Set());
      const data = await api.listEmails({ ...filters, page, size: PAGE_SIZE });
      setEmails(data.items);
      setTotal(data.total);
    } catch (e) {
      setError(e.message);
    }
  }

  const totalPages = Math.max(1, Math.ceil(total / PAGE_SIZE));
  const displayEmails = aiSearch ? aiSearch.items : emails;
  const displayTotal = aiSearch ? aiSearch.total : total;

  return (
    <div className="p-8 max-w-7xl mx-auto animate-fade-in pb-24">
      {/* Hero header */}
      <div className="mb-6">
        <div className="relative overflow-hidden rounded-3xl bg-brand-gradient p-6 text-white shadow-glow">
          <div className="absolute -right-8 -top-8 w-40 h-40 bg-white/10 rounded-full blur-2xl" />
          <div className="absolute -right-4 -bottom-12 w-32 h-32 bg-white/10 rounded-full blur-xl" />
          <div className="relative">
            <h2 className="text-2xl font-extrabold flex items-center gap-2">
              <InboxIcon size={26} /> Inbox
            </h2>
            <p className="text-sm text-white/80 mt-1">
              {displayTotal} email{displayTotal !== 1 ? "s" : ""}
              {aiSearch ? ` found · AI search` : " total"}
            </p>
          </div>
        </div>
      </div>

      {/* AI Search bar */}
      <AISearchBar
        onSearch={runAISearch}
        onClear={clearAISearch}
        loading={searchLoading}
        active={!!aiSearch}
        suggestions={aiSearch?.suggestions}
      />

      {/* AI search result info */}
      {aiSearch && (
        <div className="card p-4 mb-4 animate-slide-up">
          <div className="flex items-start justify-between gap-3 flex-wrap">
            <div className="flex items-start gap-3">
              <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-violet-500 to-fuchsia-500 flex items-center justify-center text-white flex-shrink-0 mt-0.5">
                <Sparkles size={15} />
              </div>
              <div>
                <div className="flex items-center gap-2 flex-wrap">
                  <span className="text-sm font-semibold text-slate-800">
                    {aiSearch.total} result{aiSearch.total !== 1 ? "s" : ""}
                  </span>
                  <span className="text-xs text-slate-500">for "{aiSearch.query}"</span>
                  <span
                    className={`badge ${aiSearch.ai_used ? "bg-violet-50 text-violet-700" : "bg-slate-100 text-slate-500"}`}
                  >
                    {aiSearch.ai_used ? "AI parsed" : "keyword match"}
                  </span>
                </div>
                {Object.keys(aiSearch.parsed_filters).length > 0 && (
                  <div className="flex items-center gap-1.5 mt-2 flex-wrap">
                    <Filter size={12} className="text-slate-400" />
                    {aiSearch.parsed_filters.category && (
                      <Chip icon={Tag} label={`category: ${aiSearch.parsed_filters.category}`} />
                    )}
                    {aiSearch.parsed_filters.urgency && (
                      <Chip icon={Tag} label={`urgency: ${aiSearch.parsed_filters.urgency}`} />
                    )}
                    {aiSearch.parsed_filters.status && (
                      <Chip icon={Tag} label={`status: ${aiSearch.parsed_filters.status}`} />
                    )}
                    {aiSearch.parsed_filters.since && (
                      <Chip icon={Calendar} label={`since: ${aiSearch.parsed_filters.since}`} />
                    )}
                    {aiSearch.parsed_filters.until && (
                      <Chip icon={Calendar} label={`until: ${aiSearch.parsed_filters.until}`} />
                    )}
                    {aiSearch.parsed_filters.keywords?.map((k) => (
                      <Chip key={k} icon={Search} label={k} />
                    ))}
                  </div>
                )}
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Manual filters */}
      {!aiSearch && (
        <div className="card p-4 mb-4">
          <div className="grid grid-cols-1 md:grid-cols-5 gap-3">
            <input
              type="text"
              placeholder="Search subject, sender, body…"
              value={filters.q}
              onChange={(e) => updateFilter("q", e.target.value)}
              className="px-3 py-2 bg-slate-50 border border-slate-200 rounded-xl text-sm focus:ring-2 focus:ring-brand-400 focus:border-brand-400 focus:bg-white outline-none transition-all"
            />
            <select
              value={filters.category}
              onChange={(e) => updateFilter("category", e.target.value)}
              className="px-3 py-2 bg-slate-50 border border-slate-200 rounded-xl text-sm focus:ring-2 focus:ring-brand-400 focus:bg-white outline-none transition-all"
            >
              <option value="">All categories</option>
              {categories.map((c) => (
                <option key={c.id} value={c.name}>{c.label}</option>
              ))}
            </select>
            <select
              value={filters.urgency}
              onChange={(e) => updateFilter("urgency", e.target.value)}
              className="px-3 py-2 bg-slate-50 border border-slate-200 rounded-xl text-sm focus:ring-2 focus:ring-brand-400 focus:bg-white outline-none transition-all"
            >
              <option value="">All urgency</option>
              <option value="urgent">Urgent</option>
              <option value="high">High</option>
              <option value="normal">Normal</option>
              <option value="low">Low</option>
            </select>
            <select
              value={filters.status}
              onChange={(e) => updateFilter("status", e.target.value)}
              className="px-3 py-2 bg-slate-50 border border-slate-200 rounded-xl text-sm focus:ring-2 focus:ring-brand-400 focus:bg-white outline-none transition-all"
            >
              <option value="">All statuses</option>
              <option value="pending">Pending</option>
              <option value="analyzed">Analyzed</option>
              <option value="responded">Responded</option>
              <option value="closed">Closed</option>
            </select>
            <label className="flex items-center gap-2 px-3 py-2 bg-slate-50 border border-slate-200 rounded-xl text-sm cursor-pointer">
              <input
                type="checkbox"
                checked={filters.include_archived}
                onChange={(e) => updateFilter("include_archived", e.target.checked)}
                className="rounded"
              />
              Show archived
            </label>
          </div>
        </div>
      )}

      {/* Analyze button */}
      {!aiSearch && (
        <div className="flex justify-between items-center mb-4">
          <div className="flex items-center gap-2">
            {displayEmails.length > 0 && !aiSearch && (
              <label className="flex items-center gap-2 text-sm text-slate-600 cursor-pointer">
                <input
                  type="checkbox"
                  checked={selected.size === displayEmails.length && displayEmails.length > 0}
                  onChange={toggleSelectAll}
                  className="rounded"
                />
                Select all
              </label>
            )}
          </div>
          <button
            onClick={analyzeAll}
            disabled={analyzing !== null || loading}
            className="inline-flex items-center gap-2 px-4 py-2 text-sm font-semibold text-brand-700 bg-brand-50 rounded-xl hover:bg-brand-100 disabled:opacity-50 transition-all"
          >
            <RefreshCw size={16} className={analyzing ? "animate-spin" : ""} />
            Analyze next pending
          </button>
        </div>
      )}

      {/* Error */}
      {error && (
        <div className="bg-red-50 border border-red-200 text-red-700 p-3 rounded-xl text-sm mb-4">
          {error}
        </div>
      )}

      {/* List */}
      {loading || searchLoading ? (
        <SkeletonList />
      ) : displayEmails.length === 0 ? (
        <EmptyState searching={!!aiSearch} />
      ) : (
        <div className="card divide-y divide-slate-100 overflow-hidden">
          {displayEmails.map((em, idx) => (
            <div
              key={em.id}
              className={`flex items-center gap-3 px-4 py-3 hover:bg-brand-50/40 transition-all group ${selected.has(em.id) ? "bg-indigo-50/40" : ""}`}
              style={{ animationDelay: `${idx * 30}ms` }}
            >
              {!aiSearch && (
                <input
                  type="checkbox"
                  checked={selected.has(em.id)}
                  onChange={() => toggleSelect(em.id)}
                  className="rounded flex-shrink-0"
                />
              )}
              <Avatar sender={em.sender} />
              <Link to={`/emails/${em.id}`} className="flex-1 min-w-0">
                <div className="flex items-center gap-2 flex-wrap">
                  <span className="font-semibold text-slate-900 truncate group-hover:text-brand-700 transition-colors">
                    {em.sender.replace(/<[^>]+>/g, "").trim() || em.sender}
                  </span>
                  {em.ai_used && <AIBadge used={em.ai_used} />}
                  {em.is_archived && <span className="badge bg-slate-100 text-slate-500">📦 Archived</span>}
                  {em.snoozed_until && <span className="badge bg-blue-50 text-blue-600">⏰ Snoozed</span>}
                </div>
                <div className="text-sm text-slate-600 truncate mt-0.5">
                  {em.subject || "(no subject)"}
                </div>
              </Link>
              <div className="flex items-center gap-1.5 flex-shrink-0 flex-wrap justify-end">
                {em.sentiment && <SentimentBadge sentiment={em.sentiment} />}
                {em.intent && em.intent !== "other" && <IntentBadge intent={em.intent} />}
                {em.priority_score != null && <PriorityBadge score={em.priority_score} />}
                {em.category && <CategoryBadge category={em.category} />}
                <UrgencyBadge urgency={em.urgency} />
                <StatusBadge status={em.status} />
                <span className="text-xs text-slate-400 ml-1 w-16 text-right tabular-nums">
                  {timeAgo(em.received_at)}
                </span>
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Pagination */}
      {!aiSearch && totalPages > 1 && (
        <div className="flex items-center justify-center gap-2 mt-4">
          <button
            onClick={() => setPage((p) => Math.max(1, p - 1))}
            disabled={page === 1}
            className="px-3 py-1.5 text-sm border border-slate-200 rounded-lg disabled:opacity-50 hover:bg-white transition-all"
          >
            Prev
          </button>
          <span className="text-sm text-slate-600 font-medium">
            Page {page} of {totalPages}
          </span>
          <button
            onClick={() => setPage((p) => Math.min(totalPages, p + 1))}
            disabled={page === totalPages}
            className="px-3 py-1.5 text-sm border border-slate-200 rounded-lg disabled:opacity-50 hover:bg-white transition-all"
          >
            Next
          </button>
        </div>
      )}

      {/* Bulk Action Bar */}
      <BulkActionBar
        selectedIds={[...selected]}
        onClear={() => setSelected(new Set())}
        onAction={handleBulkAction}
        categories={categories}
      />
    </div>
  );
}

function Chip({ icon: Icon, label }) {
  return (
    <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-md text-[11px] font-medium bg-slate-100 text-slate-600">
      <Icon size={10} />
      {label}
    </span>
  );
}

function SkeletonList() {
  return (
    <div className="card divide-y divide-slate-100 overflow-hidden">
      {[...Array(6)].map((_, i) => (
        <div key={i} className="flex items-center gap-3 px-4 py-3">
          <div className="w-9 h-9 rounded-full skeleton" />
          <div className="flex-1 space-y-2">
            <div className="h-3 w-1/3 rounded skeleton" />
            <div className="h-3 w-2/3 rounded skeleton" />
          </div>
          <div className="h-5 w-16 rounded-full skeleton" />
        </div>
      ))}
    </div>
  );
}

function EmptyState({ searching }) {
  return (
    <div className="card p-16 text-center">
      <div className="w-16 h-16 mx-auto rounded-2xl bg-slate-100 flex items-center justify-center mb-4">
        {searching ? <Search size={28} className="text-slate-400" /> : <Mail size={28} className="text-slate-400" />}
      </div>
      <h3 className="text-base font-semibold text-slate-700">
        {searching ? "No emails matched your search" : "No emails match your filters"}
      </h3>
      <p className="text-sm text-slate-500 mt-1">
        {searching
          ? "Try a different query or clear the AI search to see all emails."
          : "Try adjusting your filters or clear them to see everything."}
      </p>
    </div>
  );
}
