import { useState, useEffect } from "react";
import { api } from "../api";

export default function Templates() {
  const [templates, setTemplates] = useState([]);
  const [loading, setLoading] = useState(true);
  const [editing, setEditing] = useState(null);
  const [form, setForm] = useState({ name: "", subject: "", body: "", tone: "professional" });

  useEffect(() => {
    fetchTemplates();
  }, []);

  const fetchTemplates = async () => {
    try {
      const data = await api.listTemplates();
      setTemplates(data);
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      if (editing) {
        await api.updateTemplate(editing.id, form);
      } else {
        await api.createTemplate(form);
      }
      setForm({ name: "", subject: "", body: "", tone: "professional" });
      setEditing(null);
      fetchTemplates();
    } catch (e) {
      alert(e.message);
    }
  };

  const handleEdit = (tpl) => {
    setEditing(tpl);
    setForm({ name: tpl.name, subject: tpl.subject || "", body: tpl.body, tone: tpl.tone });
  };

  const handleDelete = async (id) => {
    if (!confirm("Delete this template?")) return;
    try {
      await api.deleteTemplate(id);
      fetchTemplates();
    } catch (e) {
      alert(e.message);
    }
  };

  return (
    <div className="p-8 max-w-5xl mx-auto">
      <h1 className="text-2xl font-bold text-slate-800 dark:text-slate-100 mb-6">📋 Email Templates</h1>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Form */}
        <div className="card p-6">
          <h2 className="text-lg font-semibold mb-4 text-slate-700 dark:text-slate-200">
            {editing ? "Edit Template" : "New Template"}
          </h2>
          <form onSubmit={handleSubmit} className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-slate-600 dark:text-slate-400 mb-1">Name</label>
              <input
                type="text"
                required
                value={form.name}
                onChange={(e) => setForm({ ...form, name: e.target.value })}
                placeholder="e.g. Meeting Confirmation"
                className="w-full px-3 py-2 rounded-lg border border-slate-200 dark:border-slate-600 dark:bg-slate-700 dark:text-slate-100 focus:ring-2 focus:ring-indigo-400 outline-none"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-slate-600 dark:text-slate-400 mb-1">Subject (optional)</label>
              <input
                type="text"
                value={form.subject}
                onChange={(e) => setForm({ ...form, subject: e.target.value })}
                placeholder="Re: Your inquiry"
                className="w-full px-3 py-2 rounded-lg border border-slate-200 dark:border-slate-600 dark:bg-slate-700 dark:text-slate-100 focus:ring-2 focus:ring-indigo-400 outline-none"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-slate-600 dark:text-slate-400 mb-1">Tone</label>
              <select
                value={form.tone}
                onChange={(e) => setForm({ ...form, tone: e.target.value })}
                className="w-full px-3 py-2 rounded-lg border border-slate-200 dark:border-slate-600 dark:bg-slate-700 dark:text-slate-100 focus:ring-2 focus:ring-indigo-400 outline-none"
              >
                <option value="professional">Professional</option>
                <option value="friendly">Friendly</option>
                <option value="concise">Concise</option>
              </select>
            </div>
            <div>
              <label className="block text-sm font-medium text-slate-600 dark:text-slate-400 mb-1">Body</label>
              <textarea
                required
                rows={6}
                value={form.body}
                onChange={(e) => setForm({ ...form, body: e.target.value })}
                placeholder="Hi {name}, thank you for..."
                className="w-full px-3 py-2 rounded-lg border border-slate-200 dark:border-slate-600 dark:bg-slate-700 dark:text-slate-100 focus:ring-2 focus:ring-indigo-400 outline-none font-mono text-sm"
              />
            </div>
            <div className="flex gap-2">
              <button type="submit" className="px-4 py-2 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 font-medium text-sm">
                {editing ? "Update" : "Create"} Template
              </button>
              {editing && (
                <button
                  type="button"
                  onClick={() => {
                    setEditing(null);
                    setForm({ name: "", subject: "", body: "", tone: "professional" });
                  }}
                  className="px-4 py-2 bg-slate-100 dark:bg-slate-700 dark:text-slate-200 text-slate-600 rounded-lg hover:bg-slate-200 font-medium text-sm"
                >
                  Cancel
                </button>
              )}
            </div>
          </form>
        </div>

        {/* List */}
        <div className="space-y-3">
          <h2 className="text-lg font-semibold text-slate-700 dark:text-slate-200">Your Templates ({templates.length})</h2>
          {loading ? (
            <div className="card p-6 animate-pulse h-24" />
          ) : templates.length === 0 ? (
            <div className="card p-8 text-center text-slate-400">
              No templates yet. Create one to speed up your replies!
            </div>
          ) : (
            templates.map((tpl) => (
              <div key={tpl.id} className="card p-4 hover:shadow-md transition-shadow">
                <div className="flex items-start justify-between gap-3">
                  <div className="flex-1 min-w-0">
                    <h3 className="font-semibold text-slate-800 dark:text-slate-100">{tpl.name}</h3>
                    {tpl.subject && <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">{tpl.subject}</p>}
                    <p className="text-sm text-slate-600 dark:text-slate-300 mt-1 line-clamp-2">{tpl.body}</p>
                    <span className="inline-block mt-2 px-2 py-0.5 rounded-full bg-slate-100 dark:bg-slate-700 dark:text-slate-300 text-xs capitalize text-slate-500">{tpl.tone}</span>
                  </div>
                  <div className="flex flex-col gap-1">
                    <button onClick={() => handleEdit(tpl)} className="text-xs text-indigo-600 hover:text-indigo-800">Edit</button>
                    <button onClick={() => handleDelete(tpl.id)} className="text-xs text-red-500 hover:text-red-700">Delete</button>
                  </div>
                </div>
              </div>
            ))
          )}
        </div>
      </div>
    </div>
  );
}
