import { useState } from "react";

export default function ThemeToggle({ theme, onToggle }) {
  const isDark = theme === "dark";
  return (
    <button
      onClick={() => onToggle(isDark ? "light" : "dark")}
      className="p-2 rounded-lg hover:bg-slate-100 dark:hover:bg-slate-700 transition-colors"
      title={isDark ? "Switch to light mode" : "Switch to dark mode"}
    >
      <span className="text-xl">{isDark ? "☀️" : "🌙"}</span>
    </button>
  );
}
