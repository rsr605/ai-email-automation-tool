import { useState, useEffect, useRef, useCallback } from "react";
import { useNavigate } from "react-router-dom";
import { Search, Mail, FileText, User, ArrowRight } from "lucide-react";
import { api } from "../api";

export default function CommandPalette({ open, onClose }) {
  const [query, setQuery] = useState("");
  const [results, setResults] = useState({ emails: [], templates: [], contacts: [] });
  const [selectedIndex, setSelectedIndex] = useState(0);
  const navigate = useNavigate();
  const inputRef = useRef(null);

  // Commands available in palette
  const commands = [
    { id: "go-inbox", label: "Go to Inbox", icon: "📥", action: () => navigate("/") },
    { id: "go-followups", label: "Go to Follow-ups", icon: "⏰", action: () => navigate("/follow-ups") },
    { id: "go-analytics", label: "Go to Analytics", icon: "📊", action: () => navigate("/analytics") },
    { id: "go-contacts", label: "Go to Contacts", icon: "👥", action: () => navigate("/contacts") },
    { id: "go-templates", label: "Go to Templates", icon: "📋", action: () => navigate("/templates") },
    { id: "go-settings", label: "Go to Settings", icon: "⚙️", action: () => navigate("/settings") },
    { id: "toggle-theme", label: "Toggle Dark Mode", icon: "🌙", action: () => {
      const current = localStorage.getItem("mailmind_theme") || "light";
      const next = current === "dark" ? "light" : "dark";
      localStorage.setItem("mailmind_theme", next);
      document.documentElement.classList.toggle("dark", next === "dark");
      window.location.reload();
    }},
  ];

  useEffect(() => {
    if (open && inputRef.current) {
      setQuery("");
      setSelectedIndex(0);
      setTimeout(() => inputRef.current.focus(), 50);
    }
  }, [open]);

  useEffect(() => {
    if (!query.trim() || query.length < 2) {
      setResults({ emails: [], templates: [], contacts: [] });
      return;
    }
    const timer = setTimeout(() => {
      api.commandSearch(query).then(setResults).catch(() => {});
    }, 200);
    return () => clearTimeout(timer);
  }, [query]);

  // Build flat list of all items for keyboard navigation
  const allItems = useCallback(() => {
    const items = [];
    // Commands match query
    const matchingCommands = query.trim()
      ? commands.filter((c) => c.label.toLowerCase().includes(query.toLowerCase()))
      : commands;
    matchingCommands.forEach((c) => items.push({ type: "command", ...c }));
    results.emails.forEach((e) =>
      items.push({ type: "email", id: e.id, label: e.subject || "(no subject)", sub: e.sender, data: e })
    );
    results.templates.forEach((t) =>
      items.push({ type: "template", id: t.id, label: t.name, sub: "Template" })
    );
    results.contacts.forEach((c) =>
      items.push({ type: "contact", id: c.id, label: c.name || c.email, sub: c.email, data: c })
    );
    return items;
  }, [query, results]);

  const items = allItems();

  useEffect(() => {
    setSelectedIndex(0);
  }, [query]);

  const handleKeyDown = (e) => {
    if (e.key === "ArrowDown") {
      e.preventDefault();
      setSelectedIndex((i) => Math.min(i + 1, items.length - 1));
    } else if (e.key === "ArrowUp") {
      e.preventDefault();
      setSelectedIndex((i) => Math.max(i - 1, 0));
    } else if (e.key === "Enter") {
      e.preventDefault();
      if (items[selectedIndex]) {
        handleSelect(items[selectedIndex]);
      }
    } else if (e.key === "Escape") {
      onClose();
    }
  };

  const handleSelect = (item) => {
    if (item.type === "command") {
      item.action();
      onClose();
    } else if (item.type === "email") {
      navigate(`/emails/${item.id}`);
      onClose();
    } else if (item.type === "template") {
      navigate("/templates");
      onClose();
    } else if (item.type === "contact") {
      navigate("/contacts");
      onClose();
    }
  };

  if (!open) return null;

  return (
    <div
      className="fixed inset-0 z-[100] flex items-start justify-center pt-[15vh] bg-black/20 backdrop-blur-sm"
      onClick={onClose}
    >
      <div
        className="w-full max-w-xl bg-white dark:bg-slate-800 rounded-2xl shadow-2xl border border-slate-200 dark:border-slate-700 overflow-hidden"
        onClick={(e) => e.stopPropagation()}
      >
        {/* Search input */}
        <div className="flex items-center gap-3 px-4 py-3 border-b border-slate-100 dark:border-slate-700">
          <Search size={18} className="text-slate-400 flex-shrink-0" />
          <input
            ref={inputRef}
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder="Search emails, templates, contacts, or type a command…"
            className="flex-1 bg-transparent outline-none text-sm text-slate-700 dark:text-slate-200 placeholder-slate-400"
          />
          <kbd className="text-xs px-1.5 py-0.5 rounded bg-slate-100 dark:bg-slate-700 text-slate-400">ESC</kbd>
        </div>

        {/* Results */}
        <div className="max-h-[50vh] overflow-y-auto py-2">
          {items.length === 0 && (
            <div className="px-4 py-8 text-center text-sm text-slate-400">
              {query.length < 2 ? "Start typing to search…" : "No results found"}
            </div>
          )}
          {items.map((item, idx) => (
            <button
              key={`${item.type}-${item.id}`}
              onMouseEnter={() => setSelectedIndex(idx)}
              onClick={() => handleSelect(item)}
              className={`w-full flex items-center gap-3 px-4 py-2.5 text-left transition-colors ${
                idx === selectedIndex
                  ? "bg-indigo-50 dark:bg-indigo-900/30"
                  : "hover:bg-slate-50 dark:hover:bg-slate-700/50"
              }`}
            >
              <span className="flex-shrink-0">
                {item.type === "command" && <span className="text-lg">{item.icon}</span>}
                {item.type === "email" && <Mail size={16} className="text-indigo-400" />}
                {item.type === "template" && <FileText size={16} className="text-purple-400" />}
                {item.type === "contact" && <User size={16} className="text-pink-400" />}
              </span>
              <div className="flex-1 min-w-0">
                <p className="text-sm font-medium text-slate-700 dark:text-slate-200 truncate">{item.label}</p>
                {item.sub && <p className="text-xs text-slate-400 truncate">{item.sub}</p>}
              </div>
              {idx === selectedIndex && <ArrowRight size={14} className="text-slate-300" />}
            </button>
          ))}
        </div>

        {/* Footer */}
        <div className="px-4 py-2 border-t border-slate-100 dark:border-slate-700 flex items-center justify-between text-xs text-slate-400">
          <span>↑↓ Navigate · ↵ Select · ESC Close</span>
          <span>Cmd+K</span>
        </div>
      </div>
    </div>
  );
}
