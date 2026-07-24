import { useState, useEffect } from "react";
import { api } from "../api";

export default function Contacts() {
  const [contacts, setContacts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [query, setQuery] = useState("");
  const [showForm, setShowForm] = useState(false);
  const [form, setForm] = useState({ email: "", name: "", company: "", phone: "", notes: "" });
  const [editing, setEditing] = useState(null);

  useEffect(() => {
    fetchContacts();
  }, []);

  const fetchContacts = async (q) => {
    setLoading(true);
    try {
      const data = await api.listContacts(q);
      setContacts(data);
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
        await api.updateContact(editing.id, form);
      } else {
        await api.createContact(form);
      }
      setForm({ email: "", name: "", company: "", phone: "", notes: "" });
      setEditing(null);
      setShowForm(false);
      fetchContacts();
    } catch (e) {
      alert(e.message);
    }
  };

  const handleDelete = async (id) => {
    if (!confirm("Delete this contact?")) return;
    try {
      await api.deleteContact(id);
      fetchContacts();
    } catch (e) {
      alert(e.message);
    }
  };

  return (
    <div className="p-8 max-w-5xl mx-auto">
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-2xl font-bold text-slate-800 dark:text-slate-100">👥 Contacts</h1>
        <button
          onClick={() => setShowForm(!showForm)}
          className="px-4 py-2 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 font-medium text-sm"
        >
          {showForm ? "Close" : "+ Add Contact"}
        </button>
      </div>

      {/* Search */}
      <div className="mb-6">
        <input
          type="text"
          value={query}
          onChange={(e) => {
            setQuery(e.target.value);
            fetchContacts(e.target.value);
          }}
          placeholder="Search contacts..."
          className="w-full px-4 py-2 rounded-lg border border-slate-200 dark:border-slate-600 dark:bg-slate-700 dark:text-slate-100 focus:ring-2 focus:ring-indigo-400 outline-none"
        />
      </div>

      {showForm && (
        <div className="card p-6 mb-6">
          <h2 className="text-lg font-semibold mb-4 text-slate-700 dark:text-slate-200">
            {editing ? "Edit Contact" : "New Contact"}
          </h2>
          <form onSubmit={handleSubmit} className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <input type="email" required placeholder="Email" value={form.email}
              onChange={(e) => setForm({ ...form, email: e.target.value })}
              className="px-3 py-2 rounded-lg border border-slate-200 dark:border-slate-600 dark:bg-slate-700 dark:text-slate-100 focus:ring-2 focus:ring-indigo-400 outline-none" />
            <input type="text" placeholder="Name" value={form.name}
              onChange={(e) => setForm({ ...form, name: e.target.value })}
              className="px-3 py-2 rounded-lg border border-slate-200 dark:border-slate-600 dark:bg-slate-700 dark:text-slate-100 focus:ring-2 focus:ring-indigo-400 outline-none" />
            <input type="text" placeholder="Company" value={form.company}
              onChange={(e) => setForm({ ...form, company: e.target.value })}
              className="px-3 py-2 rounded-lg border border-slate-200 dark:border-slate-600 dark:bg-slate-700 dark:text-slate-100 focus:ring-2 focus:ring-indigo-400 outline-none" />
            <input type="text" placeholder="Phone" value={form.phone}
              onChange={(e) => setForm({ ...form, phone: e.target.value })}
              className="px-3 py-2 rounded-lg border border-slate-200 dark:border-slate-600 dark:bg-slate-700 dark:text-slate-100 focus:ring-2 focus:ring-indigo-400 outline-none" />
            <textarea placeholder="Notes" rows={2} value={form.notes}
              onChange={(e) => setForm({ ...form, notes: e.target.value })}
              className="md:col-span-2 px-3 py-2 rounded-lg border border-slate-200 dark:border-slate-600 dark:bg-slate-700 dark:text-slate-100 focus:ring-2 focus:ring-indigo-400 outline-none" />
            <div className="md:col-span-2 flex gap-2">
              <button type="submit" className="px-4 py-2 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 text-sm font-medium">
                {editing ? "Update" : "Create"}
              </button>
              <button type="button" onClick={() => { setShowForm(false); setEditing(null); }}
                className="px-4 py-2 bg-slate-100 dark:bg-slate-700 dark:text-slate-200 text-slate-600 rounded-lg hover:bg-slate-200 text-sm">
                Cancel
              </button>
            </div>
          </form>
        </div>
      )}

      {/* List */}
      {loading ? (
        <div className="card p-6 animate-pulse h-24" />
      ) : contacts.length === 0 ? (
        <div className="card p-8 text-center text-slate-400">
          No contacts found. Contacts are also auto-extracted when you analyze emails.
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {contacts.map((c) => (
            <div key={c.id} className="card p-4 hover:shadow-md transition-shadow">
              <div className="flex items-start justify-between">
                <div className="flex items-center gap-3">
                  <div className="w-10 h-10 rounded-full bg-gradient-to-br from-indigo-400 to-purple-500 flex items-center justify-center text-white font-semibold">
                    {(c.name || c.email)[0].toUpperCase()}
                  </div>
                  <div>
                    <h3 className="font-semibold text-slate-800 dark:text-slate-100">{c.name || c.email.split("@")[0]}</h3>
                    <p className="text-xs text-slate-500 dark:text-slate-400">{c.email}</p>
                  </div>
                </div>
              </div>
              {c.company && <p className="text-sm text-slate-600 dark:text-slate-300 mt-2">🏢 {c.company}</p>}
              {c.phone && <p className="text-sm text-slate-600 dark:text-slate-300 mt-1">📞 {c.phone}</p>}
              {c.notes && <p className="text-xs text-slate-400 mt-2 italic">{c.notes}</p>}
              <div className="flex gap-2 mt-3">
                <button
                  onClick={() => { setEditing(c); setShowForm(true); setForm({ email: c.email, name: c.name || "", company: c.company || "", phone: c.phone || "", notes: c.notes || "" }); }}
                  className="text-xs text-indigo-600 hover:text-indigo-800"
                >
                  Edit
                </button>
                <button onClick={() => handleDelete(c.id)} className="text-xs text-red-500 hover:text-red-700">
                  Delete
                </button>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
