import { useEffect, useState } from "react";
import { api } from "../api";
import ThemeToggle from "../components/ThemeToggle";

function Section({ title, icon, children }) {
  return (
    <div className="card p-6">
      <h2 className="text-lg font-semibold text-slate-800 dark:text-slate-100 mb-4 flex items-center gap-2">
        <span>{icon}</span> {title}
      </h2>
      {children}
    </div>
  );
}

function ConnectionRow({ icon, label, enabled, detail }) {
  return (
    <div className="flex items-center justify-between py-2">
      <div className="flex items-center gap-2">
        <span>{icon}</span>
        <div>
          <p className="text-sm font-medium text-slate-700 dark:text-slate-200">{label}</p>
          {detail && <p className="text-xs text-slate-400">{detail}</p>}
        </div>
      </div>
      <span className={`px-2 py-0.5 rounded-full text-xs font-medium ${enabled ? "bg-green-50 text-green-700" : "bg-slate-100 text-slate-500"}`}>
        {enabled ? "Connected" : "Not configured"}
      </span>
    </div>
  );
}

export default function Settings() {
  const [user, setUser] = useState(null);
  const [settings, setSettings] = useState(null);
  const [connections, setConnections] = useState(null);
  const [savedPrefs, setSavedPrefs] = useState(false);
  const [rules, setRules] = useState([]);
  const [mailAccounts, setMailAccounts] = useState([]);
  const [webhooks, setWebhooks] = useState([]);
  const [showRuleForm, setShowRuleForm] = useState(false);
  const [showAccountForm, setShowAccountForm] = useState(false);
  const [showWebhookForm, setShowWebhookForm] = useState(false);

  // Rule form state
  const [ruleForm, setRuleForm] = useState({
    name: "", conditionField: "sender", conditionOp: "contains", conditionValue: "",
    actionType: "set_category", actionValue: "billing",
  });

  // Account form state
  const [accountForm, setAccountForm] = useState({
    email_address: "", imap_host: "", imap_port: 993, imap_password: "",
    smtp_host: "", smtp_port: 587, smtp_password: "",
  });

  // Webhook form state
  const [webhookForm, setWebhookForm] = useState({
    url: "", events: "new_email,followup_overdue", is_active: true,
  });

  useEffect(() => {
    Promise.all([
      api.getMe().catch(() => {}),
      api.getSettings().catch(() => {}),
      api.getConnections().catch(() => {}),
      api.listAutomationRules().catch(() => []),
      api.listMailAccounts().catch(() => []),
      api.listWebhooks().catch(() => []),
    ]).then(([u, s, c, r, ma, wh]) => {
      if (u) setUser(u);
      if (s) setSettings(s);
      if (c) setConnections(c);
      setRules(r || []);
      setMailAccounts(ma || []);
      setWebhooks(wh || []);
    });
  }, []);

  async function savePrefs() {
    try {
      await api.updateSettings({
        default_tone: settings.default_tone,
        auto_analyze: settings.auto_analyze,
        theme: settings.theme,
      });
      setSavedPrefs(true);
      setTimeout(() => setSavedPrefs(false), 2000);
    } catch (e) {
      alert(e.message);
    }
  }

  function toggleTheme(newTheme) {
    setSettings({ ...settings, theme: newTheme });
    document.documentElement.classList.toggle("dark", newTheme === "dark");
    localStorage.setItem("mailmind_theme", newTheme);
    api.updateSettings({ theme: newTheme }).catch(() => {});
  }

  async function createRule() {
    try {
      await api.createAutomationRule({
        name: ruleForm.name,
        conditions: {
          logic: "and",
          rules: [{
            field: ruleForm.conditionField,
            operator: ruleForm.conditionOp,
            value: ruleForm.conditionValue,
          }],
        },
        actions: { actions: [{ type: ruleForm.actionType, value: ruleForm.actionValue }] },
        is_active: true,
        priority: 0,
      });
      setRules(await api.listAutomationRules());
      setShowRuleForm(false);
      setRuleForm({ name: "", conditionField: "sender", conditionOp: "contains", conditionValue: "", actionType: "set_category", actionValue: "billing" });
    } catch (e) { alert(e.message); }
  }

  async function deleteRule(id) {
    if (!confirm("Delete this rule?")) return;
    await api.deleteAutomationRule(id);
    setRules(await api.listAutomationRules());
  }

  async function createAccount() {
    try {
      await api.createMailAccount(accountForm);
      setMailAccounts(await api.listMailAccounts());
      setShowAccountForm(false);
      setAccountForm({ email_address: "", imap_host: "", imap_port: 993, imap_password: "", smtp_host: "", smtp_port: 587, smtp_password: "" });
    } catch (e) { alert(e.message); }
  }

  async function deleteAccount(id) {
    if (!confirm("Delete this account?")) return;
    await api.deleteMailAccount(id);
    setMailAccounts(await api.listMailAccounts());
  }

  async function createWebhook() {
    try {
      await api.createWebhook({
        url: webhookForm.url,
        events: webhookForm.events.split(",").map(s => s.trim()).filter(Boolean),
        is_active: true,
      });
      setWebhooks(await api.listWebhooks());
      setShowWebhookForm(false);
      setWebhookForm({ url: "", events: "new_email,followup_overdue", is_active: true });
    } catch (e) { alert(e.message); }
  }

  async function deleteWebhook(id) {
    if (!confirm("Delete this webhook?")) return;
    await api.deleteWebhook(id);
    setWebhooks(await api.listWebhooks());
  }

  if (!settings) return <div className="p-8 text-center text-slate-400">Loading…</div>;

  return (
    <div className="p-8 max-w-5xl mx-auto space-y-6">
      <h1 className="text-2xl font-bold text-slate-800 dark:text-slate-100">⚙️ Settings</h1>

      {/* Account */}
      <Section title="Account" icon="👤">
        {user && (
          <div className="flex items-center gap-3">
            <div className="w-12 h-12 rounded-full bg-gradient-to-br from-indigo-400 to-purple-500 flex items-center justify-center text-white text-lg font-bold">
              {(user.name || user.email)[0].toUpperCase()}
            </div>
            <div>
              <p className="font-semibold text-slate-800 dark:text-slate-100">{user.name}</p>
              <p className="text-sm text-slate-500 dark:text-slate-400">{user.email}</p>
            </div>
          </div>
        )}
      </Section>

      {/* Appearance */}
      <Section title="Appearance" icon="🎨">
        <div className="flex items-center justify-between">
          <div>
            <p className="text-sm font-medium text-slate-700 dark:text-slate-200">Theme</p>
            <p className="text-xs text-slate-400">Switch between light and dark mode</p>
          </div>
          <ThemeToggle theme={settings.theme} onToggle={toggleTheme} />
        </div>
      </Section>

      {/* Preferences */}
      <Section title="Preferences" icon="🔧">
        <div className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-slate-600 dark:text-slate-400 mb-1">Default Reply Tone</label>
            <div className="flex gap-2">
              {["professional", "friendly", "concise"].map((t) => (
                <button
                  key={t}
                  onClick={() => setSettings({ ...settings, default_tone: t })}
                  className={`px-3 py-1.5 rounded-lg text-sm font-medium capitalize ${
                    settings.default_tone === t
                      ? "bg-indigo-600 text-white"
                      : "bg-slate-100 dark:bg-slate-700 dark:text-slate-200 text-slate-600"
                  }`}
                >
                  {t}
                </button>
              ))}
            </div>
          </div>
          <label className="flex items-center gap-2 cursor-pointer">
            <input
              type="checkbox"
              checked={settings.auto_analyze}
              onChange={(e) => setSettings({ ...settings, auto_analyze: e.target.checked })}
              className="rounded"
            />
            <span className="text-sm text-slate-700 dark:text-slate-200">Auto-analyze incoming emails</span>
          </label>
          <button onClick={savePrefs} className="px-4 py-2 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 text-sm font-medium">
            {savedPrefs ? "✓ Saved" : "Save Preferences"}
          </button>
        </div>
      </Section>

      {/* Connections */}
      <Section title="Connections" icon="🔌">
        {connections ? (
          <div>
            <ConnectionRow icon="📬" label="IMAP" enabled={connections.imap.enabled}
              detail={connections.imap.host ? `${connections.imap.host}:${connections.imap.port}` : "Not configured"} />
            <ConnectionRow icon="📤" label="SMTP" enabled={connections.smtp.enabled}
              detail={connections.smtp.host ? `${connections.smtp.host}:${connections.smtp.port}` : "Not configured"} />
            <ConnectionRow icon="🤖" label="AI Engine" enabled={connections.ai.enabled}
              detail={connections.ai.model || "Unknown"} />
          </div>
        ) : <p className="text-sm text-slate-400">Loading…</p>}
      </Section>

      {/* Mail Accounts */}
      <Section title="Mail Accounts" icon="📧">
        <div className="space-y-2 mb-4">
          {mailAccounts.length === 0 ? (
            <p className="text-sm text-slate-400">No additional accounts configured.</p>
          ) : (
            mailAccounts.map((acc) => (
              <div key={acc.id} className="flex items-center justify-between p-3 bg-slate-50 dark:bg-slate-700/50 rounded-lg">
                <div>
                  <p className="text-sm font-medium text-slate-700 dark:text-slate-200">{acc.email_address}</p>
                  <p className="text-xs text-slate-400">{acc.imap_host}:{acc.imap_port}</p>
                </div>
                <button onClick={() => deleteAccount(acc.id)} className="text-xs text-red-500 hover:text-red-700">Delete</button>
              </div>
            ))
          )}
        </div>
        {showAccountForm ? (
          <div className="grid grid-cols-2 gap-3 p-4 bg-slate-50 dark:bg-slate-700/50 rounded-lg">
            <input type="email" placeholder="Email" value={accountForm.email_address}
              onChange={(e) => setAccountForm({ ...accountForm, email_address: e.target.value })}
              className="col-span-2 px-3 py-2 text-sm rounded-lg border border-slate-200 dark:border-slate-600 dark:bg-slate-700 dark:text-slate-100 outline-none" />
            <input type="text" placeholder="IMAP host" value={accountForm.imap_host}
              onChange={(e) => setAccountForm({ ...accountForm, imap_host: e.target.value })}
              className="px-3 py-2 text-sm rounded-lg border border-slate-200 dark:border-slate-600 dark:bg-slate-700 dark:text-slate-100 outline-none" />
            <input type="number" placeholder="IMAP port" value={accountForm.imap_port}
              onChange={(e) => setAccountForm({ ...accountForm, imap_port: parseInt(e.target.value) })}
              className="px-3 py-2 text-sm rounded-lg border border-slate-200 dark:border-slate-600 dark:bg-slate-700 dark:text-slate-100 outline-none" />
            <input type="password" placeholder="IMAP password" value={accountForm.imap_password}
              onChange={(e) => setAccountForm({ ...accountForm, imap_password: e.target.value })}
              className="col-span-2 px-3 py-2 text-sm rounded-lg border border-slate-200 dark:border-slate-600 dark:bg-slate-700 dark:text-slate-100 outline-none" />
            <button onClick={createAccount} className="col-span-1 px-3 py-2 bg-indigo-600 text-white rounded-lg text-sm">Add</button>
            <button onClick={() => setShowAccountForm(false)} className="col-span-1 px-3 py-2 bg-slate-100 dark:bg-slate-600 dark:text-slate-200 rounded-lg text-sm">Cancel</button>
          </div>
        ) : (
          <button onClick={() => setShowAccountForm(true)} className="text-sm text-indigo-600 hover:text-indigo-800">+ Add Account</button>
        )}
      </Section>

      {/* Automation Rules */}
      <Section title="Automation Rules" icon="⚡">
        <div className="space-y-2 mb-4">
          {rules.length === 0 ? (
            <p className="text-sm text-slate-400">No rules yet. Create one to automate your inbox!</p>
          ) : (
            rules.map((r) => (
              <div key={r.id} className="flex items-center justify-between p-3 bg-slate-50 dark:bg-slate-700/50 rounded-lg">
                <div>
                  <p className="text-sm font-medium text-slate-700 dark:text-slate-200">{r.name}</p>
                  <p className="text-xs text-slate-400">
                    {r.is_active ? "Active" : "Inactive"} · Priority {r.priority}
                  </p>
                </div>
                <button onClick={() => deleteRule(r.id)} className="text-xs text-red-500 hover:text-red-700">Delete</button>
              </div>
            ))
          )}
        </div>
        {showRuleForm ? (
          <div className="grid grid-cols-2 gap-3 p-4 bg-slate-50 dark:bg-slate-700/50 rounded-lg">
            <input type="text" placeholder="Rule name" value={ruleForm.name}
              onChange={(e) => setRuleForm({ ...ruleForm, name: e.target.value })}
              className="col-span-2 px-3 py-2 text-sm rounded-lg border border-slate-200 dark:border-slate-600 dark:bg-slate-700 dark:text-slate-100 outline-none" />
            <select value={ruleForm.conditionField}
              onChange={(e) => setRuleForm({ ...ruleForm, conditionField: e.target.value })}
              className="px-3 py-2 text-sm rounded-lg border border-slate-200 dark:border-slate-600 dark:bg-slate-700 dark:text-slate-100 outline-none">
              <option value="sender">Sender</option>
              <option value="subject">Subject</option>
              <option value="body">Body</option>
            </select>
            <select value={ruleForm.conditionOp}
              onChange={(e) => setRuleForm({ ...ruleForm, conditionOp: e.target.value })}
              className="px-3 py-2 text-sm rounded-lg border border-slate-200 dark:border-slate-600 dark:bg-slate-700 dark:text-slate-100 outline-none">
              <option value="contains">Contains</option>
              <option value="equals">Equals</option>
              <option value="starts_with">Starts with</option>
            </select>
            <input type="text" placeholder="Value (e.g. billing@)" value={ruleForm.conditionValue}
              onChange={(e) => setRuleForm({ ...ruleForm, conditionValue: e.target.value })}
              className="col-span-2 px-3 py-2 text-sm rounded-lg border border-slate-200 dark:border-slate-600 dark:bg-slate-700 dark:text-slate-100 outline-none" />
            <select value={ruleForm.actionType}
              onChange={(e) => setRuleForm({ ...ruleForm, actionType: e.target.value })}
              className="px-3 py-2 text-sm rounded-lg border border-slate-200 dark:border-slate-600 dark:bg-slate-700 dark:text-slate-100 outline-none">
              <option value="set_category">Set Category</option>
              <option value="set_urgency">Set Urgency</option>
              <option value="set_status">Set Status</option>
              <option value="archive">Archive</option>
              <option value="schedule_followup">Schedule Follow-up</option>
            </select>
            <input type="text" placeholder="Action value" value={ruleForm.actionValue}
              onChange={(e) => setRuleForm({ ...ruleForm, actionValue: e.target.value })}
              className="px-3 py-2 text-sm rounded-lg border border-slate-200 dark:border-slate-600 dark:bg-slate-700 dark:text-slate-100 outline-none" />
            <button onClick={createRule} className="col-span-1 px-3 py-2 bg-indigo-600 text-white rounded-lg text-sm">Create</button>
            <button onClick={() => setShowRuleForm(false)} className="col-span-1 px-3 py-2 bg-slate-100 dark:bg-slate-600 dark:text-slate-200 rounded-lg text-sm">Cancel</button>
          </div>
        ) : (
          <button onClick={() => setShowRuleForm(true)} className="text-sm text-indigo-600 hover:text-indigo-800">+ Create Rule</button>
        )}
      </Section>

      {/* Webhooks */}
      <Section title="Webhooks" icon="🔔">
        <div className="space-y-2 mb-4">
          {webhooks.length === 0 ? (
            <p className="text-sm text-slate-400">No webhooks configured. Send events to Slack, Teams, etc.</p>
          ) : (
            webhooks.map((w) => (
              <div key={w.id} className="flex items-center justify-between p-3 bg-slate-50 dark:bg-slate-700/50 rounded-lg">
                <div>
                  <p className="text-sm font-medium text-slate-700 dark:text-slate-200 truncate max-w-md">{w.url}</p>
                  <p className="text-xs text-slate-400">Events: {(w.events || []).join(", ")}</p>
                </div>
                <button onClick={() => deleteWebhook(w.id)} className="text-xs text-red-500 hover:text-red-700">Delete</button>
              </div>
            ))
          )}
        </div>
        {showWebhookForm ? (
          <div className="space-y-3 p-4 bg-slate-50 dark:bg-slate-700/50 rounded-lg">
            <input type="url" placeholder="https://hooks.slack.com/..." value={webhookForm.url}
              onChange={(e) => setWebhookForm({ ...webhookForm, url: e.target.value })}
              className="w-full px-3 py-2 text-sm rounded-lg border border-slate-200 dark:border-slate-600 dark:bg-slate-700 dark:text-slate-100 outline-none" />
            <input type="text" placeholder="Events (comma-separated)" value={webhookForm.events}
              onChange={(e) => setWebhookForm({ ...webhookForm, events: e.target.value })}
              className="w-full px-3 py-2 text-sm rounded-lg border border-slate-200 dark:border-slate-600 dark:bg-slate-700 dark:text-slate-100 outline-none" />
            <div className="flex gap-2">
              <button onClick={createWebhook} className="px-3 py-2 bg-indigo-600 text-white rounded-lg text-sm">Add</button>
              <button onClick={() => setShowWebhookForm(false)} className="px-3 py-2 bg-slate-100 dark:bg-slate-600 dark:text-slate-200 rounded-lg text-sm">Cancel</button>
            </div>
          </div>
        ) : (
          <button onClick={() => setShowWebhookForm(true)} className="text-sm text-indigo-600 hover:text-indigo-800">+ Add Webhook</button>
        )}
      </Section>
    </div>
  );
}
