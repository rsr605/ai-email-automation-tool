import { useState } from "react";

const ACTIONS = [
  { key: "archive", label: "Archive", icon: "📦" },
  { key: "snooze", label: "Snooze", icon: "⏰" },
  { key: "categorize", label: "Categorize", icon: "🏷️" },
  { key: "urgency", label: "Set Urgency", icon: "⚡" },
  { key: "status", label: "Set Status", icon: "📊" },
  { key: "delete", label: "Delete", icon: "🗑️" },
];

export default function BulkActionBar({ selectedIds, onClear, onAction, categories }) {
  const [showOptions, setShowOptions] = useState(null);

  if (selectedIds.length === 0) return null;

  const handleAction = (action, value, hours) => {
    onAction(action, value, hours);
    setShowOptions(null);
  };

  return (
    <div className="fixed bottom-6 left-1/2 -translate-x-1/2 z-40 bg-white dark:bg-slate-800 rounded-2xl shadow-2xl border border-slate-200 dark:border-slate-700 px-6 py-3 flex items-center gap-4">
      <span className="text-sm font-semibold text-slate-700 dark:text-slate-200">
        {selectedIds.length} selected
      </span>
      <div className="w-px h-6 bg-slate-200 dark:bg-slate-600" />
      <div className="flex items-center gap-2">
        {ACTIONS.map((a) => (
          <div key={a.key} className="relative">
            <button
              onClick={() => setShowOptions(showOptions === a.key ? null : a.key)}
              className="px-3 py-1.5 rounded-lg text-sm font-medium text-slate-600 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-slate-700 transition-colors"
            >
              <span className="mr-1">{a.icon}</span>
              {a.label}
            </button>
            {showOptions === a.key && (
              <div className="absolute top-full mt-2 left-0 bg-white dark:bg-slate-800 rounded-lg shadow-xl border border-slate-200 dark:border-slate-700 min-w-[160px] z-50 py-1">
                {a.key === "snooze" &&
                  [1, 4, 8, 24, 72].map((h) => (
                    <button
                      key={h}
                      onClick={() => handleAction("snooze", null, h)}
                      className="w-full px-4 py-2 text-left text-sm text-slate-700 dark:text-slate-200 hover:bg-slate-50 dark:hover:bg-slate-700"
                    >
                      {h < 24 ? `${h}h` : `${h / 24}d`}
                    </button>
                  ))}
                {a.key === "categorize" &&
                  (categories || []).map((c) => (
                    <button
                      key={c.name}
                      onClick={() => handleAction("categorize", c.name)}
                      className="w-full px-4 py-2 text-left text-sm capitalize text-slate-700 dark:text-slate-200 hover:bg-slate-50 dark:hover:bg-slate-700"
                    >
                      {c.name}
                    </button>
                  ))}
                {a.key === "urgency" &&
                  ["urgent", "high", "normal", "low"].map((u) => (
                    <button
                      key={u}
                      onClick={() => handleAction("urgency", u)}
                      className="w-full px-4 py-2 text-left text-sm capitalize text-slate-700 dark:text-slate-200 hover:bg-slate-50 dark:hover:bg-slate-700"
                    >
                      {u}
                    </button>
                  ))}
                {a.key === "status" &&
                  ["pending", "analyzed", "responded", "closed"].map((s) => (
                    <button
                      key={s}
                      onClick={() => handleAction("status", s)}
                      className="w-full px-4 py-2 text-left text-sm capitalize text-slate-700 dark:text-slate-200 hover:bg-slate-50 dark:hover:bg-slate-700"
                    >
                      {s}
                    </button>
                  ))}
                {a.key === "archive" && (
                  <button
                    onClick={() => handleAction("archive")}
                    className="w-full px-4 py-2 text-left text-sm text-slate-700 dark:text-slate-200 hover:bg-slate-50 dark:hover:bg-slate-700"
                  >
                    Confirm Archive
                  </button>
                )}
                {a.key === "delete" && (
                  <button
                    onClick={() => handleAction("delete")}
                    className="w-full px-4 py-2 text-left text-sm text-red-600 hover:bg-red-50 dark:hover:bg-red-900/20"
                  >
                    Confirm Delete
                  </button>
                )}
              </div>
            )}
          </div>
        ))}
      </div>
      <button
        onClick={onClear}
        className="ml-2 p-1.5 rounded-lg text-slate-400 hover:bg-slate-100 dark:hover:bg-slate-700"
        title="Clear selection"
      >
        ✕
      </button>
    </div>
  );
}
