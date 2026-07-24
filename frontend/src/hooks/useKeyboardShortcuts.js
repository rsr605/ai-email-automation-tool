import { useEffect, useCallback } from "react";

/**
 * Global keyboard shortcuts hook.
 * Bind these actions:
 *   J / K   — navigate down/up in the inbox list
 *   E       — archive selected email
 *   S       — snooze selected email (4h default)
 *   R       — focus reply area
 *   A       — analyze with AI
 *   /       — focus search
 *   Cmd+K   — open command palette (handled in App.jsx)
 *
 * Usage:
 *   const { selectedEmailIndex, ... } = useKeyboardShortcuts({
 *     onArchive: (id) => ...,
 *     onSnooze: (id) => ...,
 *     ...
 *   });
 */
export default function useKeyboardShortcuts({
  enabled = true,
  onArchive,
  onSnooze,
  onNavigate,
  onFocusSearch,
  onAnalyze,
  onOpenCommandPalette,
} = {}) {
  const handler = useCallback(
    (e) => {
      if (!enabled) return;

      // Cmd+K / Ctrl+K — command palette
      if ((e.metaKey || e.ctrlKey) && e.key === "k") {
        e.preventDefault();
        onOpenCommandPalette?.();
        return;
      }

      // Don't trigger shortcuts when typing in inputs/textareas
      const tag = e.target.tagName.toLowerCase();
      if (tag === "input" || tag === "textarea" || tag === "select" || e.target.isContentEditable) {
        return;
      }

      switch (e.key.toLowerCase()) {
        case "j": // Down
          e.preventDefault();
          onNavigate?.("down");
          break;
        case "k": // Up
          e.preventDefault();
          onNavigate?.("up");
          break;
        case "e":
          if (onArchive) {
            e.preventDefault();
            onArchive();
          }
          break;
        case "s":
          if (onSnooze) {
            e.preventDefault();
            onSnooze();
          }
          break;
        case "r":
          e.preventDefault();
          const replyArea = document.querySelector("[data-reply-area]");
          if (replyArea) replyArea.focus();
          break;
        case "a":
          if (onAnalyze) {
            e.preventDefault();
            onAnalyze();
          }
          break;
        case "/":
          e.preventDefault();
          const searchInput = document.querySelector("[data-search-input]");
          if (searchInput) searchInput.focus();
          break;
      }
    },
    [enabled, onArchive, onSnooze, onNavigate, onFocusSearch, onAnalyze, onOpenCommandPalette]
  );

  useEffect(() => {
    window.addEventListener("keydown", handler);
    return () => window.removeEventListener("keydown", handler);
  }, [handler]);
}
