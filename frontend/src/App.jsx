import { useState, useEffect } from "react";
import { Routes, Route, NavLink, Navigate } from "react-router-dom";
import { Search } from "lucide-react";
import { useAuth } from "./components/AuthContext";
import ProtectedRoute from "./components/ProtectedRoute";
import { getToken } from "./api";
import ThemeToggle from "./components/ThemeToggle";
import NotificationBell from "./components/NotificationBell";
import CommandPalette from "./components/CommandPalette";
import Inbox from "./pages/Inbox";
import EmailDetail from "./pages/EmailDetail";
import FollowUps from "./pages/FollowUps";
import Analytics from "./pages/Analytics";
import Settings from "./pages/Settings";
import Templates from "./pages/Templates";
import Contacts from "./pages/Contacts";
import Notifications from "./pages/Notifications";
import AutomationRules from "./pages/AutomationRules";
import Snippets from "./pages/Snippets";
import Sequences from "./pages/Sequences";
import ChatSidebar from "./components/ChatSidebar";
import VelocityDashboard from "./components/VelocityDashboard";

const navItems = [
  { to: "/", label: "Inbox", icon: "📥", end: true },
  { to: "/follow-ups", label: "Follow-ups", icon: "⏰" },
  { to: "/analytics", label: "Analytics", icon: "📊" },
  { to: "/sequences", label: "Sequences", icon: "🔗" },
  { to: "/snippets", label: "Snippets", icon: "✂️" },
  { to: "/contacts", label: "Contacts", icon: "👥" },
  { to: "/templates", label: "Templates", icon: "📋" },
  { to: "/automation", label: "Rules", icon: "⚙️" },
  { to: "/notifications", label: "Activity", icon: "🔔" },
  { to: "/settings", label: "Settings", icon: "🛠️" },
];

function Sidebar({ onOpenPalette }) {
  const { user, logout } = useAuth();
  const initials = (user?.name || user?.email || "?")[0]?.toUpperCase();

  return (
    <aside className="fixed left-0 top-0 h-screen w-64 glass border-r border-slate-200/50 dark:border-slate-700/50 z-30 flex flex-col">
      {/* Logo + Command Button */}
      <div className="p-6 pb-3">
        <h1 className="text-xl font-extrabold text-gradient">MailMind</h1>
        <p className="text-xs text-slate-400 dark:text-slate-500">AI Email Automation</p>
        <button
          onClick={onOpenPalette}
          className="mt-3 w-full flex items-center gap-2 px-3 py-2 text-xs text-slate-500 dark:text-slate-400 bg-slate-100 dark:bg-slate-700/50 rounded-lg hover:bg-slate-200 dark:hover:bg-slate-700 transition-all"
        >
          <Search size={14} />
          <span>Quick search…</span>
          <kbd className="ml-auto text-[10px] px-1.5 py-0.5 rounded bg-white dark:bg-slate-800 text-slate-400">⌘K</kbd>
        </button>
      </div>

      {/* Nav */}
      <nav className="flex-1 px-3 space-y-1">
        {navItems.map((item) => (
          <NavLink
            key={item.to}
            to={item.to}
            end={item.end}
            className={({ isActive }) =>
              `flex items-center gap-3 px-3 py-2.5 rounded-xl text-sm font-medium transition-all ${
                isActive
                  ? "bg-brand-gradient text-white shadow-glow"
                  : "text-slate-600 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-slate-700/50"
              }`
            }
          >
            <span className="text-base">{item.icon}</span>
            {item.label}
          </NavLink>
        ))}
      </nav>

      {/* User + Theme + Notifications */}
      <div className="p-3 border-t border-slate-200/50 dark:border-slate-700/50">
        <div className="flex items-center justify-between mb-3 px-2">
          <NotificationBell token={getToken()} />
          <ThemeToggleWrapper />
        </div>
        {user && (
          <div className="flex items-center gap-3 px-2">
            <div className="w-9 h-9 rounded-full bg-gradient-to-br from-indigo-400 to-purple-500 flex items-center justify-center text-white font-semibold text-sm">
              {initials}
            </div>
            <div className="flex-1 min-w-0">
              <p className="text-sm font-medium text-slate-700 dark:text-slate-200 truncate">{user.name}</p>
              <p className="text-xs text-slate-400 truncate">{user.email}</p>
            </div>
            <button
              onClick={logout}
              className="text-xs text-slate-400 hover:text-red-500 transition-colors"
              title="Sign out"
            >
              ⏻
            </button>
          </div>
        )}
      </div>
    </aside>
  );
}

function ThemeToggleWrapper() {
  const [theme, setTheme] = useState(() => {
    if (typeof window === "undefined") return "light";
    return localStorage.getItem("mailmind_theme") || "light";
  });

  const toggle = (newTheme) => {
    setTheme(newTheme);
    localStorage.setItem("mailmind_theme", newTheme);
    document.documentElement.classList.toggle("dark", newTheme === "dark");
  };

  return <ThemeToggle theme={theme} onToggle={toggle} />;
}

export default function App() {
  const [showPalette, setShowPalette] = useState(false);
  const [showChat, setShowChat] = useState(false);

  // Apply theme on mount
  useEffect(() => {
    const stored = localStorage.getItem("mailmind_theme") || "light";
    document.documentElement.classList.toggle("dark", stored === "dark");
  }, []);

  // Global Cmd+K keyboard shortcut
  useEffect(() => {
    const handler = (e) => {
      if ((e.metaKey || e.ctrlKey) && e.key === "k") {
        e.preventDefault();
        setShowPalette((p) => !p);
      }
    };
    window.addEventListener("keydown", handler);
    return () => window.removeEventListener("keydown", handler);
  }, []);

  return (
    <div className="min-h-screen bg-gradient-to-b from-slate-50 to-slate-100 dark:from-slate-900 dark:to-slate-800 transition-colors">
      <Sidebar onOpenPalette={() => setShowPalette(true)} />
      <main className="ml-0 lg:ml-64 min-h-screen">
        <Routes>
          <Route path="/login" element={<Navigate to="/" />} />
          <Route path="/" element={
            <ProtectedRoute><Inbox /></ProtectedRoute>
          } />
          <Route path="/emails/:id" element={
            <ProtectedRoute><EmailDetail /></ProtectedRoute>
          } />
          <Route path="/follow-ups" element={
            <ProtectedRoute><FollowUps /></ProtectedRoute>
          } />
          <Route path="/analytics" element={
            <ProtectedRoute><Analytics /></ProtectedRoute>
          } />
          <Route path="/contacts" element={
            <ProtectedRoute><Contacts /></ProtectedRoute>
          } />
          <Route path="/templates" element={
            <ProtectedRoute><Templates /></ProtectedRoute>
          } />
          <Route path="/automation" element={
            <ProtectedRoute><AutomationRules /></ProtectedRoute>
          } />
          <Route path="/snippets" element={
            <ProtectedRoute><Snippets /></ProtectedRoute>
          } />
          <Route path="/sequences" element={
            <ProtectedRoute><Sequences /></ProtectedRoute>
          } />
          <Route path="/notifications" element={
            <ProtectedRoute><Notifications /></ProtectedRoute>
          } />
          <Route path="/settings" element={
            <ProtectedRoute><Settings /></ProtectedRoute>
          } />
          <Route path="*" element={<Navigate to="/" />} />
        </Routes>
      </main>
      <CommandPalette
        open={showPalette}
        onClose={() => setShowPalette(false)}
      />

      {/* Floating Chat Button */}
      <button
        onClick={() => setShowChat(true)}
        className={`fixed bottom-6 right-6 z-40 w-14 h-14 rounded-full bg-brand-gradient text-white shadow-glow flex items-center justify-center hover:scale-105 transition-all ${showChat ? "hidden" : "flex"}`}
        title="Ask Inbox AI"
      >
        💬
      </button>

      {/* Chat Sidebar */}
      <ChatSidebar open={showChat} onClose={() => setShowChat(false)} />
    </div>
  );
}
