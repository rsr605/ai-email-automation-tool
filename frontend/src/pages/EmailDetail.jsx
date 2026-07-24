import { useEffect, useState } from "react";
import { useParams, Link } from "react-router-dom";
import { ArrowLeft } from "lucide-react";
import { api } from "../api";
import { UrgencyBadge, CategoryBadge, StatusBadge, AIBadge } from "../components/Badges";
import SentimentBadge from "../components/SentimentBadge";
import IntentBadge from "../components/IntentBadge";
import Avatar from "../components/Avatar";
import AISummaryPanel from "../components/AISummaryPanel";
import ThreadView from "../components/ThreadView";
import ReadReceiptBadge from "../components/ReadReceiptBadge";
import UndoSendToast from "../components/UndoSendToast";
import PriorityBadge from "../components/PriorityBadge";
import EmailCoachPanel from "../components/EmailCoachPanel";

function formatDate(d) {
  if (!d) return "—";
  return new Date(d).toLocaleString();
}

export default function EmailDetail() {
  const { id } = useParams();
  const [email, setEmail] = useState(null);
  const [replies, setReplies] = useState([]);
  const [notes, setNotes] = useState([]);
  const [templates, setTemplates] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [analyzing, setAnalyzing] = useState(false);
  const [editingReply, setEditingReply] = useState(null);
  const [editText, setEditText] = useState("");
  const [noteText, setNoteText] = useState("");
  const [scheduleAt, setScheduleAt] = useState("");
  const [undoToast, setUndoToast] = useState(null);

  useEffect(() => {
    fetchData();
  }, [id]);

  const fetchData = async () => {
    setLoading(true);
    try {
      const [em, reps, nts, tpls] = await Promise.all([
        api.getEmail(id),
        api.listReplies(id),
        api.listNotes(id),
        api.listTemplates().catch(() => []),
      ]);
      setEmail(em);
      setReplies(reps);
      setNotes(nts);
      setTemplates(tpls);
    } catch (e) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  };

  async function handleAnalyze() {
    setAnalyzing(true);
    try {
      await api.analyzeEmail(id);
      fetchData();
    } catch (e) {
      setError(e.message);
    } finally {
      setAnalyzing(false);
    }
  }

  async function handleGhostwrite() {
    if (!email) return;
    setError(null);
    try {
      await api.ghostwrite(email.id);
      fetchData();
    } catch (e) {
      setError(e.message || "Ghostwrite failed");
    }
  }

  async function handleSend(reply) {
    try {
      const body = editingReply === reply.id ? editText : undefined;
      await api.sendReply(reply.id, body);
      setEditingReply(null);
      // Show undo toast for 10 seconds
      setUndoToast({ replyId: reply.id, subject: email?.subject });
      fetchData();
    } catch (e) {
      setError(e.message);
    }
  }

  async function handleUndoSend() {
    if (!undoToast) return;
    try {
      await api.undoSend(undoToast.replyId);
      setUndoToast(null);
      fetchData();
    } catch (e) {
      setError(e.message);
    }
  }

  async function handleSchedule(reply) {
    if (!scheduleAt) {
      alert("Pick a date/time first");
      return;
    }
    try {
      const body = editingReply === reply.id ? editText : undefined;
      await api.scheduleReply(reply.id, new Date(scheduleAt).toISOString(), body);
      setEditingReply(null);
      setScheduleAt("");
      fetchData();
    } catch (e) {
      setError(e.message);
    }
  }

  async function handleSnooze(hours) {
    try {
      await api.snoozeEmail(id, hours);
      fetchData();
    } catch (e) {
      setError(e.message);
    }
  }

  async function handleArchive() {
    try {
      await api.archiveEmail(id);
      fetchData();
    } catch (e) {
      setError(e.message);
    }
  }

  async function handleAddNote() {
    if (!noteText.trim()) return;
    try {
      await api.addNote(id, noteText);
      setNoteText("");
      fetchData();
    } catch (e) {
      setError(e.message);
    }
  }

  async function handleDeleteNote(noteId) {
    try {
      await api.deleteNote(id, noteId);
      fetchData();
    } catch (e) {
      setError(e.message);
    }
  }

  function applyTemplate(tpl) {
    setEditingReply("new");
    setEditText(tpl.body);
  }

  if (loading) return <div className="p-8 text-center text-slate-400">Loading…</div>;
  if (error) return <div className="p-8 text-center text-red-500">{error}</div>;
  if (!email) return <div className="p-8 text-center text-slate-400">Email not found</div>;

  return (
    <div className="p-8 max-w-6xl mx-auto">
      <Link to="/" className="inline-flex items-center gap-1 text-sm text-slate-500 hover:text-slate-700 mb-4">
        <ArrowLeft size={16} /> Back to inbox
      </Link>

      {error && <div className="bg-red-50 border border-red-200 text-red-700 p-3 rounded-xl text-sm mb-4">{error}</div>}

      {/* Email header */}
      <div className="card p-6 mb-4">
        <div className="flex items-start gap-4">
          <Avatar sender={email.sender} size="lg" />
          <div className="flex-1 min-w-0">
            <div className="flex items-center gap-2 flex-wrap">
              <h1 className="text-xl font-bold text-slate-900">{email.subject || "(no subject)"}</h1>
              {email.ai_used && <AIBadge used={email.ai_used} />}
            </div>
            <p className="text-sm text-slate-600 mt-1">
              <strong>From:</strong> {email.sender}
              {email.recipient && <span> · <strong>To:</strong> {email.recipient}</span>}
            </p>
            <p className="text-xs text-slate-400 mt-1">Received: {formatDate(email.received_at)}</p>
            <div className="flex items-center gap-2 flex-wrap mt-3">
              {email.category && <CategoryBadge category={email.category} />}
              <UrgencyBadge urgency={email.urgency} />
              <StatusBadge status={email.status} />
              {email.sentiment && <SentimentBadge sentiment={email.sentiment} />}
              {email.intent && email.intent !== "other" && <IntentBadge intent={email.intent} />}
              {email.priority_score != null && <PriorityBadge score={email.priority_score} />}
              {email.is_archived && <span className="badge bg-slate-100 text-slate-500">📦 Archived</span>}
              {email.snoozed_until && (
                <span className="badge bg-blue-50 text-blue-600">
                  ⏰ Snoozed until {formatDate(email.snoozed_until)}
                </span>
              )}
            </div>
          </div>
        </div>

        {/* Action buttons */}
        <div className="flex items-center gap-2 flex-wrap mt-4 pt-4 border-t border-slate-100">
          <button
            onClick={handleAnalyze}
            disabled={analyzing}
            className="px-3 py-1.5 text-sm font-medium text-indigo-600 bg-indigo-50 rounded-lg hover:bg-indigo-100 disabled:opacity-50"
          >
            {analyzing ? "Analyzing…" : email.status === "pending" ? "Analyze with AI" : "Re-analyze"}
          </button>
          {!email.is_archived ? (
            <button onClick={handleArchive} className="px-3 py-1.5 text-sm font-medium text-slate-600 bg-slate-100 rounded-lg hover:bg-slate-200">
              📦 Archive
            </button>
          ) : (
            <button onClick={() => api.unarchiveEmail(id).then(fetchData)} className="px-3 py-1.5 text-sm font-medium text-slate-600 bg-slate-100 rounded-lg hover:bg-slate-200">
              Unarchive
            </button>
          )}
          <div className="relative group">
            <button className="px-3 py-1.5 text-sm font-medium text-slate-600 bg-slate-100 rounded-lg hover:bg-slate-200">
              ⏰ Snooze
            </button>
            <div className="absolute top-full mt-1 left-0 bg-white rounded-lg shadow-xl border border-slate-200 py-1 z-20 hidden group-hover:block min-w-[120px]">
              {[1, 4, 8, 24, 72].map((h) => (
                <button
                  key={h}
                  onClick={() => handleSnooze(h)}
                  className="w-full px-4 py-1.5 text-left text-sm text-slate-700 hover:bg-slate-50"
                >
                  {h < 24 ? `${h}h` : `${h / 24}d`}
                </button>
              ))}
            </div>
          </div>
        </div>
      </div>

      {/* AI Summary + Intent Panel */}
      {email && (
        <div className="mb-4">
          <AISummaryPanel email={email} onUpdate={(updated) => setEmail(updated)} />
        </div>
      )}

      {/* Thread view */}
      {email?.thread_id && (
        <div className="mb-4">
          <ThreadView threadId={email.thread_id} onSelectEmail={() => {}} />
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
        {/* Main column */}
        <div className="lg:col-span-2 space-y-4">
          {/* Email body */}
          <div className="card p-6">
            <h2 className="text-sm font-semibold text-slate-500 mb-2">Email Body</h2>
            <div className="text-sm text-slate-700 whitespace-pre-wrap font-mono bg-slate-50 dark:bg-slate-800 dark:text-slate-200 p-4 rounded-lg">
              {email.body}
            </div>
          </div>

          {/* Entities */}
          {email.entities && Object.keys(email.entities).length > 0 && (
            <div className="card p-6">
              <h2 className="text-sm font-semibold text-slate-500 mb-3">Extracted Entities</h2>
              {email.entities.summary && (
                <p className="text-sm text-slate-700 dark:text-slate-300 mb-3 italic">"{email.entities.summary}"</p>
              )}
              <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
                {email.entities.dates?.length > 0 && (
                  <div>
                    <p className="text-xs font-semibold text-slate-400 mb-1">📅 Dates</p>
                    {email.entities.dates.map((d, i) => <p key={i} className="text-xs text-slate-600 dark:text-slate-300">{d}</p>)}
                  </div>
                )}
                {email.entities.amounts?.length > 0 && (
                  <div>
                    <p className="text-xs font-semibold text-slate-400 mb-1">💰 Amounts</p>
                    {email.entities.amounts.map((a, i) => <p key={i} className="text-xs text-slate-600 dark:text-slate-300">{a}</p>)}
                  </div>
                )}
                {email.entities.contacts?.length > 0 && (
                  <div>
                    <p className="text-xs font-semibold text-slate-400 mb-1">👤 Contacts</p>
                    {email.entities.contacts.map((c, i) => <p key={i} className="text-xs text-slate-600 dark:text-slate-300">{c}</p>)}
                  </div>
                )}
              </div>
            </div>
          )}

          {/* Replies */}
          <div className="card p-6">
            <h2 className="text-sm font-semibold text-slate-500 mb-3 flex items-center gap-2">
              AI Reply Suggestions
              {email && (
                <button
                  onClick={handleGhostwrite}
                  className="text-xs px-2 py-1 rounded-lg bg-purple-50 text-purple-700 hover:bg-purple-100 font-medium"
                  title="Generate reply in your writing style"
                >
                  ✍️ Ghostwrite
                </button>
              )}
            </h2>
            {replies.length === 0 ? (
              <p className="text-sm text-slate-400">No replies yet. Click "Analyze with AI" to generate suggestions.</p>
            ) : (
              <div className="space-y-3">
                {replies.map((r) => (
                  <div key={r.id} className="border border-slate-200 dark:border-slate-600 rounded-lg p-3">
                    <div className="flex items-center justify-between mb-2">
                      <div className="flex items-center gap-2">
                        <span className="badge bg-indigo-50 text-indigo-700 capitalize">{r.tone}</span>
                        {r.ai_used && <AIBadge used={r.ai_used} />}
                        {r.is_scheduled && <span className="badge bg-blue-50 text-blue-600">⏰ Scheduled {formatDate(r.scheduled_at)}</span>}
                        {r.used && <span className="badge bg-green-50 text-green-700">✓ Sent</span>}
                        {r.used && <ReadReceiptBadge replyId={r.id} />}
                      </div>
                    </div>
                    {editingReply === r.id ? (
                      <textarea
                        rows={5}
                        value={editText}
                        onChange={(e) => setEditText(e.target.value)}
                        className="w-full px-3 py-2 text-sm rounded-lg border border-slate-200 dark:border-slate-600 dark:bg-slate-700 dark:text-slate-100 focus:ring-2 focus:ring-indigo-400 outline-none font-mono"
                      />
                    ) : (
                      <p className="text-sm text-slate-700 dark:text-slate-300 whitespace-pre-wrap">{r.body}</p>
                    )}
                    {!r.used && (
                      <div className="flex items-center gap-2 flex-wrap mt-3">
                        <button onClick={() => { setEditingReply(r.id); setEditText(r.body); }} className="text-xs text-indigo-600 hover:text-indigo-800">
                          {editingReply === r.id ? "Done editing" : "Edit"}
                        </button>
                        <button onClick={() => handleSend(r)} className="text-xs text-green-600 hover:text-green-800 font-medium">
                          Send Now
                        </button>
                        <EmailCoachPanel replyId={r.id} replyBody={r.body} />
                        {editingReply === r.id && (
                          <>
                            <span className="text-xs text-slate-400">|</span>
                            <input type="datetime-local" value={scheduleAt} onChange={(e) => setScheduleAt(e.target.value)}
                              className="text-xs px-2 py-1 rounded border border-slate-200 dark:border-slate-600 dark:bg-slate-700 dark:text-slate-100" />
                            <button onClick={() => handleSchedule(r)} className="text-xs text-blue-600 hover:text-blue-800">
                              Schedule Send
                            </button>
                          </>
                        )}
                      </div>
                    )}
                  </div>
                ))}
              </div>
            )}

            {/* Template insertion */}
            {templates.length > 0 && (
              <div className="mt-4 pt-3 border-t border-slate-100">
                <p className="text-xs font-semibold text-slate-400 mb-2">📋 Insert from template:</p>
                <div className="flex flex-wrap gap-2">
                  {templates.map((t) => (
                    <button
                      key={t.id}
                      onClick={() => applyTemplate(t)}
                      className="px-2 py-1 text-xs rounded-lg bg-slate-100 dark:bg-slate-700 dark:text-slate-300 text-slate-600 hover:bg-indigo-50 hover:text-indigo-600"
                    >
                      {t.name}
                    </button>
                  ))}
                </div>
              </div>
            )}
          </div>
        </div>

        {/* Sidebar */}
        <div className="space-y-4">
          {/* Notes */}
          <div className="card p-4">
            <h2 className="text-sm font-semibold text-slate-500 mb-3">📝 Internal Notes</h2>
            <div className="space-y-2 mb-3">
              {notes.length === 0 ? (
                <p className="text-xs text-slate-400">No notes yet.</p>
              ) : (
                notes.map((n) => (
                  <div key={n.id} className="bg-amber-50 dark:bg-amber-900/20 rounded-lg p-2 group">
                    <p className="text-xs text-slate-700 dark:text-slate-200">{n.body}</p>
                    <div className="flex items-center justify-between mt-1">
                      <span className="text-xs text-slate-400">{new Date(n.created_at).toLocaleString()}</span>
                      <button onClick={() => handleDeleteNote(n.id)} className="text-xs text-red-400 hover:text-red-600 opacity-0 group-hover:opacity-100">
                        Delete
                      </button>
                    </div>
                  </div>
                ))
              )}
            </div>
            <textarea
              rows={2}
              value={noteText}
              onChange={(e) => setNoteText(e.target.value)}
              placeholder="Add a note…"
              className="w-full px-2 py-1.5 text-xs rounded-lg border border-slate-200 dark:border-slate-600 dark:bg-slate-700 dark:text-slate-100 focus:ring-2 focus:ring-indigo-400 outline-none"
            />
            <button onClick={handleAddNote} disabled={!noteText.trim()}
              className="mt-2 w-full px-3 py-1.5 text-xs font-medium bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 disabled:opacity-50">
              Add Note
            </button>
          </div>

          {/* Follow-ups */}
          {email.follow_ups && email.follow_ups.length > 0 && (
            <div className="card p-4">
              <h2 className="text-sm font-semibold text-slate-500 mb-3">⏰ Follow-ups</h2>
              {email.follow_ups.map((fu) => (
                <div key={fu.id} className="text-xs text-slate-600 dark:text-slate-300 mb-2">
                  <span className={`badge ${fu.status === "overdue" ? "bg-red-50 text-red-700" : fu.status === "done" ? "bg-green-50 text-green-700" : "bg-blue-50 text-blue-700"}`}>
                    {fu.status}
                  </span>
                  <span className="ml-2">Due: {formatDate(fu.due_at)}</span>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>

      {/* Undo Send Toast */}
      {undoToast && (
        <UndoSendToast
          replyId={undoToast.replyId}
          subject={undoToast.subject}
          onUndo={handleUndoSend}
          onExpire={() => {}}
          onClose={() => setUndoToast(null)}
        />
      )}
    </div>
  );
}
