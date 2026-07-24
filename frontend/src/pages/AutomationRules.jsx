import { useState, useEffect, useCallback } from "react";
import { api } from "../api";
import { Zap, Plus, Trash2, Power } from "lucide-react";

export default function AutomationRules() {
  const [rules, setRules] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [showForm, setShowForm] = useState(false);
  const [formData, setFormData] = useState({
    name: "",
    conditions: { keyword: "", sender_contains: "", category: "", urgency: "" },
    actions: { set_category: "", set_urgency: "", snooze_hours: "", mark_archived: "" },
  });

  const fetchRules = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await api.listAutomationRules();
      setRules(data || []);
    } catch (e) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => { fetchRules(); }, [fetchRules]);

  const toggleRule = async (rule) => {
    try {
      await api.updateAutomationRule(rule.id, { is_active: !rule.is_active });
      fetchRules();
    } catch (e) { setError(e.message); }
  };

  const deleteRule = async (id) => {
    if (!confirm("Delete this automation rule?")) return;
    try {
      await api.deleteAutomationRule(id);
      fetchRules();
    } catch (e) { setError(e.message); }
  };

  const handleCreate = async (e) => {
    e.preventDefault();
    // Build clean conditions/actions objects (strip empty values)
    const conditions = {};
    Object.entries(formData.conditions).forEach(([k, v]) => { if (v) conditions[k] = v; });
    const actions = {};
    Object.entries(formData.actions).forEach(([k, v]) => { if (v) actions[k] = v; });

    if (!formData.name.trim()) return;
    try {
      await api.createAutomationRule({
        name: formData.name,
        conditions,
        actions,
        is_active: true,
      });
      setShowForm(false);
      setFormData({
        name: "",
        conditions: { keyword: "", sender_contains: "", category: "", urgency: "" },
        actions: { set_category: "", set_urgency: "", snooze_hours: "", mark_archived: "" },
      });
      fetchRules();
    } catch (e) { setError(e.message); }
  };

  const renderConditions = (conditions) => {
    if (!conditions) return "No conditions";
    return Object.entries(conditions)
      .filter(([, v]) => v)
      .map(([k, v]) => `${k.replace(/_/g, " ")}: ${v}`)
      .join(" · ");
  };

  const renderActions = (actions) => {
    if (!actions) return "No actions";
    return Object.entries(actions)
      .filter(([, v]) => v)
      .map(([k, v]) => `${k.replace(/_/g, " ")} → ${v}`)
      .join(" · ");
  };

  return (
    <div className="p-8 max-w-5xl mx-auto animate-fade-in">
      {/* Header */}
      <div className="mb-6 flex items-center justify-between flex-wrap gap-3">
        <div>
          <h2 className="text-2xl font-extrabold text-slate-900 dark:text-slate-100 flex items-center gap-2">
            <Zap size={24} className="text-amber-500" /> Automation Rules
          </h2>
          <p className="text-sm text-slate-500 dark:text-slate-400 mt-1">
            Create smart rules to automatically categorize, snooze, and route emails
          </p>
        </div>
        <button
          onClick={() => setShowForm(!showForm)}
          className="inline-flex items-center gap-2 px-4 py-2 text-sm font-semibold text-white bg-brand-gradient rounded-xl hover:shadow-glow transition-all"
        >
          <Plus size={16} /> New Rule
        </button>
      </div>

      {error && (
        <div className="bg-red-50 border border-red-200 text-red-700 p-3 rounded-xl text-sm mb-4">{error}</div>
      )}

      {/* Create form */}
      {showForm && (
        <form onSubmit={handleCreate} className="card p-6 mb-6 space-y-4 animate-slide-up">
          <h3 className="text-base font-bold text-slate-800 dark:text-slate-200">Create Automation Rule</h3>

          <div>
            <label className="text-xs font-semibold text-slate-500 dark:text-slate-400">Rule Name</label>
            <input
              type="text"
              placeholder="e.g. Urgent client emails"
              value={formData.name}
              onChange={(e) => setFormData({ ...formData, name: e.target.value })}
              className="mt-1 w-full px-3 py-2 text-sm bg-slate-50 dark:bg-slate-700 dark:text-slate-200 border border-slate-200 dark:border-slate-600 rounded-lg outline-none focus:ring-2 focus:ring-brand-400"
            />
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="text-xs font-semibold text-slate-500 dark:text-slate-400">Conditions (WHEN email matches)</label>
              <div className="mt-1 space-y-2">
                <input type="text" placeholder="Keyword in subject/body" value={formData.conditions.keyword}
                  onChange={(e) => setFormData({ ...formData, conditions: { ...formData.conditions, keyword: e.target.value } })}
                  className="w-full px-3 py-2 text-sm bg-slate-50 dark:bg-slate-700 dark:text-slate-200 border border-slate-200 dark:border-slate-600 rounded-lg outline-none focus:ring-2 focus:ring-brand-400" />
                <input type="text" placeholder="Sender contains" value={formData.conditions.sender_contains}
                  onChange={(e) => setFormData({ ...formData, conditions: { ...formData.conditions, sender_contains: e.target.value } })}
                  className="w-full px-3 py-2 text-sm bg-slate-50 dark:bg-slate-700 dark:text-slate-200 border border-slate-200 dark:border-slate-600 rounded-lg outline-none focus:ring-2 focus:ring-brand-400" />
                <select value={formData.conditions.category}
                  onChange={(e) => setFormData({ ...formData, conditions: { ...formData.conditions, category: e.target.value } })}
                  className="w-full px-3 py-2 text-sm bg-slate-50 dark:bg-slate-700 dark:text-slate-200 border border-slate-200 dark:border-slate-600 rounded-lg outline-none">
                  <option value="">Any category</option>
                  <option value="work">Work</option>
                  <option value="personal">Personal</option>
                    <option value="billing">Billing</option>
                  <option value="support">Support</option>
                  <option value="marketing">Marketing</option>
                </select>
                <select value={formData.conditions.urgency}
                  onChange={(e) => setFormData({ ...formData, conditions: { ...formData.conditions, urgency: e.target.value } })}
                  className="w-full px-3 py-2 text-sm bg-slate-50 dark:bg-slate-700 dark:text-slate-200 border border-slate-200 dark:border-slate-600 rounded-lg outline-none">
                  <option value="">Any urgency</option>
                  <option value="urgent">Urgent</option>
                  <option value="high">High</option>
                  <option value="normal">Normal</option>
                  <option value="low">Low</option>
                </select>
              </div>
            </div>

            <div>
              <label className="text-xs font-semibold text-slate-500 dark:text-slate-400">Actions (THEN do)</label>
              <div className="mt-1 space-y-2">
                <select value={formData.actions.set_category}
                  onChange={(e) => setFormData({ ...formData, actions: { ...formData.actions, set_category: e.target.value } })}
                  className="w-full px-3 py-2 text-sm bg-slate-50 dark:bg-slate-700 dark:text-slate-200 border border-slate-200 dark:border-slate-600 rounded-lg outline-none">
                  <option value="">Don't change category</option>
                  <option value="work">Set to Work</option>
                  <option value="billing">Set to Billing</option>
                  <option value="support">Set to Support</option>
                  <option value="personal">Set to Personal</option>
                </select>
                <select value={formData.actions.set_urgency}
                  onChange={(e) => setFormData({ ...formData, actions: { ...formData.actions, set_urgency: e.target.value } })}
                  className="w-full px-3 py-2 text-sm bg-slate-50 dark:bg-slate-700 dark:text-slate-200 border border-slate-200 dark:border-slate-600 rounded-lg outline-none">
                  <option value="">Don't change urgency</option>
                  <option value="urgent">Set Urgent</option>
                  <option value="high">Set High</option>
                  <option value="normal">Set Normal</option>
                  <option value="low">Set Low</option>
                </select>
                <input type="number" placeholder="Snooze for N hours" value={formData.actions.snooze_hours}
                  onChange={(e) => setFormData({ ...formData, actions: { ...formData.actions, snooze_hours: e.target.value } })}
                  className="w-full px-3 py-2 text-sm bg-slate-50 dark:bg-slate-700 dark:text-slate-200 border border-slate-200 dark:border-slate-600 rounded-lg outline-none focus:ring-2 focus:ring-brand-400" />
                <label className="flex items-center gap-2 text-sm text-slate-600 dark:text-slate-300">
                  <input type="checkbox" checked={!!formData.actions.mark_archived}
                    onChange={(e) => setFormData({ ...formData, actions: { ...formData.actions, mark_archived: e.target.checked ? "true" : "" } })}
                    className="rounded" />
                  Auto-archive
                </label>
              </div>
            </div>
          </div>

          <div className="flex gap-2">
            <button type="submit" className="px-4 py-2 text-sm font-semibold text-white bg-brand-gradient rounded-xl hover:shadow-glow transition-all">
              Create Rule
            </button>
            <button type="button" onClick={() => setShowForm(false)}
              className="px-4 py-2 text-sm font-medium text-slate-600 bg-slate-100 dark:bg-slate-700 dark:text-slate-300 rounded-xl hover:bg-slate-200 transition-all">
              Cancel
            </button>
          </div>
        </form>
      )}

      {/* Rules list */}
      {loading ? (
        <div className="space-y-3">
          {[...Array(3)].map((_, i) => (
            <div key={i} className="card p-4">
              <div className="h-4 w-1/3 rounded skeleton mb-2" />
              <div className="h-3 w-2/3 rounded skeleton" />
            </div>
          ))}
        </div>
      ) : rules.length === 0 ? (
        <div className="card p-16 text-center">
          <Zap size={40} className="text-slate-300 mx-auto mb-3" />
          <h3 className="text-base font-semibold text-slate-600 dark:text-slate-300">No automation rules yet</h3>
          <p className="text-sm text-slate-400 mt-1">Create rules to automate repetitive email workflows.</p>
          <button onClick={() => setShowForm(true)}
            className="mt-4 inline-flex items-center gap-2 px-4 py-2 text-sm font-semibold text-white bg-brand-gradient rounded-xl hover:shadow-glow transition-all">
            <Plus size={16} /> Create Your First Rule
          </button>
        </div>
      ) : (
        <div className="space-y-3">
          {rules.map((rule) => (
            <div key={rule.id} className={`card p-4 ${!rule.is_active ? "opacity-60" : ""}`}>
              <div className="flex items-start justify-between gap-3">
                <div className="flex items-start gap-3 flex-1 min-w-0">
                  <div className={`w-10 h-10 rounded-xl flex items-center justify-center text-lg flex-shrink-0 ${rule.is_active ? "bg-amber-50 text-amber-600" : "bg-slate-100 text-slate-400"}`}>
                    <Zap size={20} />
                  </div>
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center gap-2 flex-wrap">
                      <h3 className="text-sm font-semibold text-slate-800 dark:text-slate-200">{rule.name}</h3>
                      <span className={`badge ${rule.is_active ? "bg-green-50 text-green-700" : "bg-slate-100 text-slate-500"}`}>
                        {rule.is_active ? "● Active" : "○ Paused"}
                      </span>
                    </div>
                    <div className="mt-1 space-y-0.5">
                      <p className="text-xs text-slate-500 dark:text-slate-400">
                        <span className="font-medium">IF</span> {renderConditions(rule.conditions)}
                      </p>
                      <p className="text-xs text-slate-500 dark:text-slate-400">
                        <span className="font-medium">THEN</span> {renderActions(rule.actions)}
                      </p>
                    </div>
                  </div>
                </div>
                <div className="flex items-center gap-1 flex-shrink-0">
                  <button onClick={() => toggleRule(rule)}
                    className="p-2 text-slate-400 hover:text-amber-600 hover:bg-amber-50 rounded-lg transition-all"
                    title={rule.is_active ? "Pause" : "Activate"}>
                    <Power size={16} />
                  </button>
                  <button onClick={() => deleteRule(rule.id)}
                    className="p-2 text-slate-400 hover:text-red-600 hover:bg-red-50 rounded-lg transition-all"
                    title="Delete">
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
