import { useState, useEffect, useCallback } from "react";
import { api } from "../api";
import { Code2, Plus, Trash2, Copy } from "lucide-react";

export default function Snippets() {
  const [snippets, setSnippets] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [showForm, setShowForm] = useState(false);
  const [formData, setFormData] = useState({ shortcut: "", title: "", body: "", category: "" });

  const fetchSnippets = useCallback(async () => {
    setLoading(true);
    try {
      const data = await api.listSnippets();
      setSnippets(data || []);
    } catch (e) { setError(e.message); }
    finally { setLoading(false); }
  }, []);

  useEffect(() => { fetchSnippets(); }, [fetchSnippets]);

  const handleCreate = async (e) => {
    e.preventDefault();
    if (!formData.shortcut || !formData.title || !formData.body) return;
    try {
      await api.createSnippet({
        shortcut: formData.shortcut,
        title: formData.title,
        body: formData.body,
        category: formData.category || undefined,
      });
      setShowForm(false);
      setFormData({ shortcut: "", title: "", body: "", category: "" });
      fetchSnippets();
    } catch (e) { setError(e.message); }
  };

  const handleDelete = async (id) => {
    if (!confirm("Delete this snippet?")) return;
    try { await api.deleteSnippet(id); fetchSnippets(); }
    catch (e) { setError(e.message); }
  };

  const handleCopy = (body) => {
    navigator.clipboard.writeText(body);
  };

  return (
    <div className="p-8 max-w-5xl mx-auto animate-fade-in">
      <div className="mb-6 flex items-center justify-between">
        <div>
          <h2 className="text-2xl font-extrabold text-slate-900 dark:text-slate-100 flex items-center gap-2">
            <Code2 size={24} className="text-brand-600" /> Snippet Library
          </h2>
          <p className="text-sm text-slate-500 dark:text-slate-400 mt-1">
            Reusable text snippets with dynamic variables like {"{{first_name}}"}
          </p>
        </div>
        <button onClick={() => setShowForm(!showForm)} className="inline-flex items-center gap-2 px-4 py-2 text-sm font-semibold text-white bg-brand-gradient rounded-xl hover:shadow-glow transition-all">
          <Plus size={16} /> New Snippet
        </button>
      </div>

      {error && <div className="bg-red-50 border border-red-200 text-red-700 p-3 rounded-xl text-sm mb-4">{error}</div>}

      {showForm && (
        <form onSubmit={handleCreate} className="card p-6 mb-6 space-y-3 animate-slide-up">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
            <div>
              <label className="text-xs font-semibold text-slate-500">Shortcut (trigger text)</label>
              <input type="text" placeholder="e.g. /intro" value={formData.shortcut}
                onChange={(e) => setFormData({ ...formData, shortcut: e.target.value })}
                className="mt-1 w-full px-3 py-2 text-sm bg-slate-50 dark:bg-slate-700 dark:text-slate-200 border border-slate-200 dark:border-slate-600 rounded-lg" />
            </div>
            <div>
              <label className="text-xs font-semibold text-slate-500">Title</label>
              <input type="text" placeholder="e.g. Introduction Email" value={formData.title}
                onChange={(e) => setFormData({ ...formData, title: e.target.value })}
                className="mt-1 w-full px-3 py-2 text-sm bg-slate-50 dark:bg-slate-700 dark:text-slate-200 border border-slate-200 dark:border-slate-600 rounded-lg" />
            </div>
          </div>
          <div>
            <label className="text-xs font-semibold text-slate-500">Body (supports {"{{variables}}"})</label>
            <textarea rows="4" placeholder="Hi {{first_name}}, thanks for reaching out…" value={formData.body}
              onChange={(e) => setFormData({ ...formData, body: e.target.value })}
              className="mt-1 w-full px-3 py-2 text-sm bg-slate-50 dark:bg-slate-700 dark:text-slate-200 border border-slate-200 dark:border-slate-600 rounded-lg" />
          </div>
          <div>
            <label className="text-xs font-semibold text-slate-500">Category (optional)</label>
            <input type="text" placeholder="e.g. greetings" value={formData.category}
              onChange={(e) => setFormData({ ...formData, category: e.target.value })}
              className="mt-1 w-full px-3 py-2 text-sm bg-slate-50 dark:bg-slate-700 dark:text-slate-200 border border-slate-200 dark:border-slate-600 rounded-lg" />
          </div>
          <button type="submit" className="px-4 py-2 text-sm font-semibold text-white bg-brand-gradient rounded-xl">Create Snippet</button>
        </form>
      )}

      {loading ? (
        <div className="space-y-2">{[...Array(3)].map((_, i) => <div key={i} className="card p-4 skeleton h-20" />)}</div>
      ) : snippets.length === 0 ? (
        <div className="card p-16 text-center">
          <Code2 size={40} className="text-slate-300 mx-auto mb-3" />
          <h3 className="text-base font-semibold text-slate-600 dark:text-slate-300">No snippets yet</h3>
          <p className="text-sm text-slate-400 mt-1">Create reusable text to speed up your replies.</p>
        </div>
      ) : (
        <div className="space-y-2">
          {snippets.map((s) => (
            <div key={s.id} className="card p-4">
              <div className="flex items-start justify-between gap-3">
                <div className="flex-1 min-w-0">
                  <div className="flex items-center gap-2 flex-wrap">
                    <code className="px-2 py-0.5 text-xs font-mono bg-brand-50 text-brand-700 rounded">{s.shortcut}</code>
                    <span className="text-sm font-semibold text-slate-800 dark:text-slate-200">{s.title}</span>
                    {s.category && <span className="badge bg-slate-100 text-slate-500">{s.category}</span>}
                    {s.times_used > 0 && <span className="text-xs text-slate-400">Used {s.times_used}×</span>}
                  </div>
                  <p className="text-xs text-slate-500 dark:text-slate-400 mt-1 line-clamp-2">{s.body}</p>
                </div>
                <div className="flex items-center gap-1">
                  <button onClick={() => handleCopy(s.body)} className="p-2 text-slate-400 hover:text-brand-600 rounded-lg hover:bg-brand-50" title="Copy">
                    <Copy size={16} />
                  </button>
                  <button onClick={() => handleDelete(s.id)} className="p-2 text-slate-400 hover:text-red-600 rounded-lg hover:bg-red-50" title="Delete">
                    <Trash2 size={16} />
                  </button>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
