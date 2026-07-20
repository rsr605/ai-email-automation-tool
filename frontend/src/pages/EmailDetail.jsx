import { useEffect, useState } from "react";
import { useParams, useNavigate, Link } from "react-router-dom";
import { ArrowLeft, RefreshCw, Send, Sparkles, Clock, Tag, Calendar, User, AtSign } from "lucide-react";
import { api } from "../api";
import { UrgencyBadge, CategoryBadge, StatusBadge, AIBadge } from "../components/Badges";
import Avatar from "../components/Avatar";

function formatDate(d) {
  return new Date(d).toLocaleString(undefined, {
    dateStyle: "medium",
    timeStyle: "short",
  });
}

export default function EmailDetail() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [email, setEmail] = useState(null);
  const [replies, setReplies] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [analyzing, setAnalyzing] = useState(false);
  const [sendingId, setSendingId] = useState(null);
  const [editingReply, setEditingReply] = useState(null);
  const [editText, setEditText] = useState("");

  function load() {
    setLoading(true);
    Promise.all([api.getEmail(id), api.listReplies(id)])
      .then(([em, reps]) => {
        setEmail(em);
        setReplies(reps);
      })
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false));
  }

  useEffect(load, [id]);

  function analyze() {
    setAnalyzing(true);
    setError(null);
    api
      .analyzeEmail(id)
      .then(load)
      .catch((e) => setError(e.message))
      .finally(() => setAnalyzing(false));
  }

  function startEdit(reply) {
    setEditingReply(reply.id);
    setEditText(reply.body);
  }

  function sendReply(replyId) {
    setSendingId(replyId);
    api
      .sendReply(replyId)
      .then(load)
      .catch((e) => setError(e.message))
      .finally(() => setSendingId(null));
  }

  if (loading) {
    return (
      <div className="p-8 max-w-5xl mx-auto space-y-4">
        <div className="h-5 w-24 skeleton rounded" />
        <div className="card p-6 space-y-3">
          <div className="h-6 w-2/3 skeleton rounded" />
          <div className="h-4 w-1/3 skeleton rounded" />
          <div className="h-32 skeleton rounded-xl mt-4" />
        </div>
      </div>
    );
  }
  if (error && !email) {
    return (
      <div className="p-8 max-w-5xl mx-auto">
        <div className="bg-red-50 border border-red-200 text-red-700 p-3 rounded-xl text-sm mb-4">
          {error}
        </div>
        <Link to="/" className="text-brand-600 hover:underline text-sm font-medium">
          ← Back to inbox
        </Link>
      </div>
    );
  }
  if (!email) return null;

  const entities = email.entities || {};
  const hasEntities =
    entities.dates?.length > 0 ||
    entities.amounts?.length > 0 ||
    entities.contacts?.length > 0 ||
    entities.summary;

  return (
    <div className="p-8 max-w-5xl mx-auto animate-fade-in">
      <button
        onClick={() => navigate(-1)}
        className="inline-flex items-center gap-1 text-sm text-slate-500 hover:text-brand-700 mb-4 font-medium transition-colors"
      >
        <ArrowLeft size={16} /> Back to inbox
      </button>

      {/* Email card */}
      <div className="card p-6 mb-6">
        {/* Header */}
        <div className="flex items-start gap-4 mb-5">
          <Avatar sender={email.sender} size="lg" />
          <div className="flex-1 min-w-0">
            <h1 className="text-xl font-bold text-slate-900 mb-2 break-words leading-snug">
              {email.subject || "(no subject)"}
            </h1>
            <div className="space-y-1 text-sm">
              <div className="flex items-center gap-1.5 text-slate-600">
                <AtSign size={13} className="text-slate-400" />
                <span className="font-medium">{email.sender}</span>
              </div>
              {email.recipient && (
                <div className="flex items-center gap-1.5 text-slate-600">
                  <User size={13} className="text-slate-400" />
                  {email.recipient}
                </div>
              )}
              <div className="flex items-center gap-1.5 text-slate-500">
                <Calendar size={13} className="text-slate-400" />
                {formatDate(email.received_at)}
              </div>
            </div>
          </div>
          <div className="flex flex-col gap-1.5 items-end flex-shrink-0">
            {email.category && <CategoryBadge category={email.category} />}
            <UrgencyBadge urgency={email.urgency} />
            <StatusBadge status={email.status} />
            {email.ai_used && <AIBadge used={email.ai_used} />}
          </div>
        </div>

        {/* Body */}
        <div className="bg-slate-50 rounded-xl p-4 text-sm text-slate-800 whitespace-pre-wrap font-mono leading-relaxed border border-slate-200/60">
          {email.body}
        </div>

        {/* Entities */}
        {hasEntities && (
          <div className="mt-5 rounded-xl bg-gradient-to-br from-violet-50 to-fuchsia-50 border border-violet-200/60 p-4">
            <h3 className="text-xs font-bold text-violet-700 uppercase tracking-wide mb-2 flex items-center gap-1.5">
              <Sparkles size={12} /> Extracted by AI
            </h3>
            {entities.summary && (
              <p className="text-sm text-slate-700 italic mb-3 leading-relaxed">"{entities.summary}"</p>
            )}
            <div className="flex flex-wrap gap-3 text-xs">
              {entities.dates?.length > 0 && (
                <EntityChip icon={Calendar} label="Dates" value={entities.dates.join(", ")} />
              )}
              {entities.amounts?.length > 0 && (
                <EntityChip icon={Tag} label="Amounts" value={entities.amounts.join(", ")} />
              )}
              {entities.contacts?.length > 0 && (
                <EntityChip icon={User} label="Contacts" value={entities.contacts.join(", ")} />
              )}
            </div>
          </div>
        )}

        {/* Analyze action */}
        <div className="mt-5 flex gap-2">
          <button
            onClick={analyze}
            disabled={analyzing}
            className="inline-flex items-center gap-2 px-4 py-2.5 text-sm font-semibold text-white bg-brand-gradient rounded-xl shadow-sm hover:opacity-90 disabled:opacity-50 transition-all"
          >
            {analyzing ? <RefreshCw size={16} className="animate-spin" /> : <Sparkles size={16} />}
            {analyzing ? "Analyzing…" : email.status === "pending" ? "Analyze with AI" : "Re-analyze"}
          </button>
        </div>

        {error && (
          <div className="bg-red-50 border border-red-200 text-red-700 p-3 rounded-xl text-sm mt-4">
            {error}
          </div>
        )}
      </div>

      {/* Replies */}
      <div className="card p-6">
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-lg font-bold text-slate-900 flex items-center gap-2">
            <Sparkles size={18} className="text-violet-500" /> AI Reply Suggestions
          </h2>
          {replies.some((r) => r.ai_used) && (
            <span className="badge bg-violet-50 text-violet-700">
              <Sparkles size={11} /> AI-generated
            </span>
          )}
        </div>

        {replies.length === 0 ? (
          <div className="text-center py-10">
            <div className="w-14 h-14 mx-auto rounded-2xl bg-violet-50 flex items-center justify-center mb-3">
              <Sparkles size={24} className="text-violet-400" />
            </div>
            <p className="text-sm text-slate-600 font-medium">No reply suggestions yet</p>
            <p className="text-xs text-slate-400 mt-1">
              Click "Analyze with AI" above to generate suggestions.
            </p>
          </div>
        ) : (
          <div className="space-y-3">
            {replies.map((reply) => (
              <div
                key={reply.id}
                className={`rounded-xl p-4 border-2 transition-all ${
                  reply.used
                    ? "border-emerald-200 bg-emerald-50/50"
                    : "border-slate-200 bg-white hover:border-violet-200"
                }`}
              >
                <div className="flex items-center justify-between mb-2">
                  <div className="flex items-center gap-2">
                    <span className="badge bg-slate-100 text-slate-600 capitalize">{reply.tone}</span>
                    {reply.ai_used && <AIBadge used={reply.ai_used} />}
                    {reply.used && (
                      <span className="badge bg-emerald-100 text-emerald-700">sent ✓</span>
                    )}
                  </div>
                  {!reply.used && (
                    <div className="flex gap-1">
                      <button
                        onClick={() => startEdit(reply)}
                        className="px-2.5 py-1 text-xs font-medium text-slate-600 hover:bg-slate-100 rounded-md transition-colors"
                      >
                        Edit
                      </button>
                      <button
                        onClick={() => sendReply(reply.id)}
                        disabled={sendingId === reply.id}
                        className="inline-flex items-center gap-1 px-3 py-1 text-xs font-semibold text-white bg-brand-gradient rounded-md hover:opacity-90 disabled:opacity-50 transition-all"
                      >
                        <Send size={12} />
                        {sendingId === reply.id ? "Sending…" : "Send"}
                      </button>
                    </div>
                  )}
                </div>
                {editingReply === reply.id ? (
                  <div>
                    <textarea
                      value={editText}
                      onChange={(e) => setEditText(e.target.value)}
                      className="w-full px-3 py-2 border border-slate-200 rounded-lg text-sm font-mono focus:ring-2 focus:ring-brand-400 focus:border-brand-400 outline-none transition-all"
                      rows={Math.min(12, editText.split("\n").length + 1)}
                    />
                    <div className="flex gap-2 mt-2">
                      <button
                        onClick={() => setEditingReply(null)}
                        className="px-2.5 py-1 text-xs font-medium text-slate-600 hover:bg-slate-100 rounded-md transition-colors"
                      >
                        Done
                      </button>
                      <span className="text-xs text-slate-400 self-center">
                        (edits stay local until you Send)
                      </span>
                    </div>
                  </div>
                ) : (
                  <pre className="whitespace-pre-wrap text-sm text-slate-800 font-sans leading-relaxed">
                    {reply.body}
                  </pre>
                )}
                {reply.sent_at && (
                  <div className="mt-2 text-xs text-slate-400">Sent {formatDate(reply.sent_at)}</div>
                )}
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Follow-ups */}
      {email.follow_ups && email.follow_ups.length > 0 && (
        <div className="card p-6 mt-6">
          <h2 className="text-lg font-bold text-slate-900 mb-3 flex items-center gap-2">
            <Clock size={18} className="text-brand-500" /> Follow-ups
          </h2>
          <div className="space-y-2">
            {email.follow_ups.map((fu) => (
              <div key={fu.id} className="flex items-center justify-between text-sm">
                <span className="text-slate-700">
                  Due {formatDate(fu.due_at)}
                  {fu.notes && <span className="text-slate-400 ml-2">— {fu.notes}</span>}
                </span>
                <span
                  className={`badge ${
                    fu.status === "overdue"
                      ? "bg-red-50 text-red-700"
                      : fu.status === "done"
                      ? "bg-emerald-50 text-emerald-700"
                      : "bg-blue-50 text-blue-700"
                  }`}
                >
                  {fu.status}
                </span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

function EntityChip({ icon: Icon, label, value }) {
  return (
    <div className="flex items-center gap-1.5 bg-white/60 rounded-lg px-2 py-1">
      <Icon size={11} className="text-violet-500" />
      <span className="font-semibold text-slate-600">{label}:</span>
      <span className="text-slate-700">{value}</span>
    </div>
  );
}
