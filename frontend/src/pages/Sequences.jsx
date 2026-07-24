import { useState, useEffect, useCallback } from "react";
import { api } from "../api";
import { GitBranch, Plus, Trash2, Play, Users } from "lucide-react";

export default function Sequences() {
  const [sequences, setSequences] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [showForm, setShowForm] = useState(false);
  const [enrollFor, setEnrollFor] = useState(null);
  const [enrollEmail, setEnrollEmail] = useState("");
  const [enrollName, setEnrollName] = useState("");

  const fetchSeq = useCallback(async () => {
    setLoading(true);
    try { setSequences(await api.listSequences() || []); }
    catch (e) { setError(e.message); }
    finally { setLoading(false); }
  }, []);

  useEffect(() => { fetchSeq(); }, [fetchSeq]);

  const [formData, setFormData] = useState({
    name: "", description: "",
    steps: [{ step_order: 0, subject: "", body: "", delay_hours: 24, tone: "professional" }],
  });

  const addStep = () => setFormData({
    ...formData,
    steps: [...formData.steps, { step_order: formData.steps.length, subject: "", body: "", delay_hours: 24, tone: "professional" }],
  });
  const removeStep = (i) => setFormData({ ...formData, steps: formData.steps.filter((_, idx) => idx !== i) });
  const updateStep = (i, field, val) => {
    const steps = [...formData.steps];
    steps[i] = { ...steps[i], [field]: val };
    setFormData({ ...formData, steps });
  };

  const handleCreate = async (e) => {
    e.preventDefault();
    if (!formData.name || formData.steps.length === 0) return;
    try {
      await api.createSequence({
        name: formData.name,
        description: formData.description || undefined,
        steps: formData.steps.map((s, i) => ({ ...s, step_order: i })),
      });
      setShowForm(false);
      setFormData({ name: "", description: "", steps: [{ step_order: 0, subject: "", body: "", delay_hours: 24, tone: "professional" }] });
      fetchSeq();
    } catch (e) { setError(e.message); }
  };

  const handleDelete = async (id) => {
    if (!confirm("Delete this sequence?")) return;
    try { await api.deleteSequence(id); fetchSeq(); }
    catch (e) { setError(e.message); }
  };

  const handleEnroll = async (seqId) => {
    if (!enrollEmail) return;
    try {
      await api.enrollContact(seqId, enrollEmail, enrollName || null);
      setEnrollFor(null); setEnrollEmail(""); setEnrollName("");
      fetchSeq();
    } catch (e) { setError(e.message); }
  };

  return (
    <div className="p-8 max-w-5xl mx-auto animate-fade-in">
      <div className="mb-6 flex items-center justify-between">
        <div>
          <h2 className="text-2xl font-extrabold text-slate-900 dark:text-slate-100 flex items-center gap-2">
            <GitBranch size={24} className="text-brand-600" /> Email Sequences
          </h2>
          <p className="text-sm text-slate-500 dark:text-slate-400 mt-1">
            Multi-step automated email cadences with delays and stop conditions
          </p>
        </div>
        <button onClick={() => setShowForm(!showForm)} className="inline-flex items-center gap-2 px-4 py-2 text-sm font-semibold text-white bg-brand-gradient rounded-xl hover:shadow-glow transition-all">
          <Plus size={16} /> New Sequence
        </button>
      </div>

      {error && <div className="bg-red-50 border border-red-200 text-red-700 p-3 rounded-xl text-sm mb-4">{error}</div>}

      {showForm && (
        <form onSubmit={handleCreate} className="card p-6 mb-6 space-y-4 animate-slide-up">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
            <input type="text" placeholder="Sequence name" value={formData.name}
              onChange={(e) => setFormData({ ...formData, name: e.target.value })}
              className="px-3 py-2 text-sm bg-slate-50 dark:bg-slate-700 dark:text-slate-200 border border-slate-200 dark:border-slate-600 rounded-lg" />
            <input type="text" placeholder="Description (optional)" value={formData.description}
              onChange={(e) => setFormData({ ...formData, description: e.target.value })}
              className="px-3 py-2 text-sm bg-slate-50 dark:bg-slate-700 dark:text-slate-200 border border-slate-200 dark:border-slate-600 rounded-lg" />
          </div>

          {formData.steps.map((step, i) => (
            <div key={i} className="border border-slate-200 dark:border-slate-600 rounded-xl p-4 space-y-2">
              <div className="flex items-center justify-between">
                <span className="text-xs font-bold text-brand-600">Step {i + 1}</span>
                {formData.steps.length > 1 && (
                  <button type="button" onClick={() => removeStep(i)} className="text-xs text-red-500 hover:text-red-700">Remove</button>
                )}
              </div>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-2">
                <input type="text" placeholder="Subject" value={step.subject}
                  onChange={(e) => updateStep(i, "subject", e.target.value)}
                  className="px-3 py-2 text-sm bg-slate-50 dark:bg-slate-700 dark:text-slate-200 border border-slate-200 dark:border-slate-600 rounded-lg" />
                <div className="flex gap-2">
                  <input type="number" placeholder="Delay (hrs)" value={step.delay_hours}
                    onChange={(e) => updateStep(i, "delay_hours", parseInt(e.target.value) || 24)}
                    className="w-32 px-3 py-2 text-sm bg-slate-50 dark:bg-slate-700 dark:text-slate-200 border border-slate-200 dark:border-slate-600 rounded-lg" />
                  <select value={step.tone} onChange={(e) => updateStep(i, "tone", e.target.value)}
                    className="flex-1 px-3 py-2 text-sm bg-slate-50 dark:bg-slate-700 dark:text-slate-200 border border-slate-200 dark:border-slate-600 rounded-lg">
                    <option value="professional">Professional</option>
                    <option value="friendly">Friendly</option>
                    <option value="concise">Concise</option>
                  </select>
                </div>
              </div>
              <textarea rows="2" placeholder="Email body…" value={step.body}
                onChange={(e) => updateStep(i, "body", e.target.value)}
                className="w-full px-3 py-2 text-sm bg-slate-50 dark:bg-slate-700 dark:text-slate-200 border border-slate-200 dark:border-slate-600 rounded-lg" />
            </div>
          ))}

          <button type="button" onClick={addStep} className="text-sm text-brand-600 font-medium hover:text-brand-700">+ Add Step</button>
          <button type="submit" className="block px-4 py-2 text-sm font-semibold text-white bg-brand-gradient rounded-xl">Create Sequence</button>
        </form>
      )}

      {loading ? (
        <div className="space-y-2">{[...Array(2)].map((_, i) => <div key={i} className="card p-4 skeleton h-24" />)}</div>
      ) : sequences.length === 0 ? (
        <div className="card p-16 text-center">
          <GitBranch size={40} className="text-slate-300 mx-auto mb-3" />
          <h3 className="text-base font-semibold text-slate-600 dark:text-slate-300">No sequences yet</h3>
          <p className="text-sm text-slate-400 mt-1">Create automated multi-step email cadences.</p>
        </div>
      ) : (
        <div className="space-y-3">
          {sequences.map((seq) => (
            <div key={seq.id} className="card p-4">
              <div className="flex items-start justify-between gap-3">
                <div className="flex-1">
                  <div className="flex items-center gap-2 flex-wrap">
                    <h3 className="text-sm font-semibold text-slate-800 dark:text-slate-200">{seq.name}</h3>
                    <span className={`badge ${seq.is_active ? "bg-green-50 text-green-700" : "bg-slate-100 text-slate-500"}`}>
                      {seq.is_active ? "● Active" : "○ Paused"}
                    </span>
                    <span className="badge bg-brand-50 text-brand-700">{seq.steps?.length || 0} steps</span>
                  </div>
                  {seq.description && <p className="text-xs text-slate-500 mt-1">{seq.description}</p>}
                  {/* Step timeline */}
                  <div className="flex items-center gap-1 mt-2 flex-wrap">
                    {seq.steps?.map((step, i) => (
                      <div key={i} className="flex items-center gap-1">
                        {i > 0 && <span className="text-xs text-slate-400">→ {step.delay_hours}h →</span>}
                        <div className="px-2 py-1 text-xs bg-slate-100 dark:bg-slate-700 text-slate-600 dark:text-slate-300 rounded-lg">
                          Step {i + 1}
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
                <div className="flex items-center gap-1">
                  <button onClick={() => setEnrollFor(enrollFor === seq.id ? null : seq.id)}
                    className="p-2 text-slate-400 hover:text-brand-600 rounded-lg hover:bg-brand-50" title="Enroll contact">
                    <Users size={16} />
                  </button>
                  <button onClick={() => handleDelete(seq.id)}
                    className="p-2 text-slate-400 hover:text-red-600 rounded-lg hover:bg-red-50" title="Delete">
                    <Trash2 size={16} />
                  </button>
                </div>
              </div>
              {/* Enroll form */}
              {enrollFor === seq.id && (
                <div className="mt-3 flex gap-2 animate-slide-up">
                  <input type="text" placeholder="contact@email.com" value={enrollEmail}
                    onChange={(e) => setEnrollEmail(e.target.value)}
                    className="flex-1 px-3 py-2 text-sm bg-slate-50 dark:bg-slate-700 dark:text-slate-200 border border-slate-200 dark:border-slate-600 rounded-lg" />
                  <input type="text" placeholder="Name (optional)" value={enrollName}
                    onChange={(e) => setEnrollName(e.target.value)}
                    className="w-40 px-3 py-2 text-sm bg-slate-50 dark:bg-slate-700 dark:text-slate-200 border border-slate-200 dark:border-slate-600 rounded-lg" />
                  <button onClick={() => handleEnroll(seq.id)}
                    className="px-3 py-2 text-sm font-semibold text-white bg-brand-gradient rounded-lg">Enroll</button>
                </div>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
