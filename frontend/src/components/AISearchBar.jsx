import { useState } from "react";
import { Sparkles, Search, X, Loader2 } from "lucide-react";

const EXAMPLES = [
  "Urgent emails",
  "Unanswered support",
  "Billing from last week",
  "Security alerts",
  "Invoices",
];

/**
 * AI-powered natural-language search bar.
 * Props:
 *   onSearch(query)  — called when user submits
 *   onClear()        — called when user clears
 *   loading          — show spinner
 *   active           — is an AI search currently applied?
 *   suggestions      — optional list of suggestion strings from the backend
 */
export default function AISearchBar({ onSearch, onClear, loading, active, suggestions = [] }) {
  const [value, setValue] = useState("");

  function submit(e) {
    e.preventDefault();
    const q = value.trim();
    if (!q) return;
    onSearch(q);
  }

  function clear() {
    setValue("");
    onClear();
  }

  const chips = suggestions.length ? suggestions : EXAMPLES;

  return (
    <div className="mb-6">
      {/* Search bar */}
      <form onSubmit={submit} className="relative">
        <div
          className={`flex items-center gap-2 rounded-2xl border-2 bg-white pl-4 pr-2 py-2 transition-all ${
            active
              ? "border-violet-400 shadow-glow"
              : "border-slate-200 shadow-soft focus-within:border-brand-400 focus-within:shadow-glow"
          }`}
        >
          <div className="flex items-center gap-2 flex-1">
            {active ? (
              <Sparkles size={18} className="text-violet-500 flex-shrink-0" />
            ) : (
              <Search size={18} className="text-slate-400 flex-shrink-0" />
            )}
            <input
              type="text"
              value={value}
              onChange={(e) => setValue(e.target.value)}
              placeholder="Ask AI: “urgent billing emails”, “unanswered support”, “from last week”…"
              className="flex-1 bg-transparent outline-none text-sm text-slate-800 placeholder:text-slate-400"
            />
            {value && (
              <button
                type="button"
                onClick={() => setValue("")}
                className="p-1 text-slate-400 hover:text-slate-600 hover:bg-slate-100 rounded-md transition-colors"
              >
                <X size={14} />
              </button>
            )}
          </div>
          <button
            type="submit"
            disabled={loading || !value.trim()}
            className="inline-flex items-center gap-1.5 px-4 py-2 text-sm font-semibold text-white bg-brand-gradient rounded-xl shadow-sm hover:opacity-90 disabled:opacity-40 disabled:cursor-not-allowed transition-all"
          >
            {loading ? (
              <Loader2 size={14} className="animate-spin" />
            ) : (
              <Sparkles size={14} />
            )}
            {loading ? "Searching…" : "Ask AI"}
          </button>
        </div>
      </form>

      {/* Example chips */}
      {!active && (
        <div className="flex items-center gap-2 mt-3 flex-wrap">
          <span className="text-xs text-slate-400 font-medium">Try:</span>
          {chips.slice(0, 6).map((chip) => (
            <button
              key={chip}
              onClick={() => {
                setValue(chip);
                onSearch(chip);
              }}
              className="px-2.5 py-1 text-xs font-medium text-slate-600 bg-white border border-slate-200 rounded-full hover:border-brand-300 hover:text-brand-700 hover:bg-brand-50 transition-all"
            >
              {chip}
            </button>
          ))}
        </div>
      )}

      {/* Clear active search */}
      {active && (
        <button
          onClick={clear}
          className="mt-3 inline-flex items-center gap-1 text-xs font-medium text-violet-600 hover:text-violet-800 transition-colors"
        >
          <X size={12} /> Clear AI search
        </button>
      )}
    </div>
  );
}
