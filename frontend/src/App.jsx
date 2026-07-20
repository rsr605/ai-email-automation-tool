import { NavLink, Outlet } from "react-router-dom";
import { Inbox as InboxIcon, Clock, BarChart3, Mail, Sparkles } from "lucide-react";

const navItems = [
  { to: "/", label: "Inbox", icon: InboxIcon, end: true },
  { to: "/follow-ups", label: "Follow-ups", icon: Clock },
  { to: "/analytics", label: "Analytics", icon: BarChart3 },
];

export default function App() {
  return (
    <div className="min-h-screen flex bg-slate-50">
      {/* Sidebar */}
      <aside className="w-64 glass border-r border-slate-200/70 flex flex-col fixed inset-y-0 left-0 z-20">
        {/* Logo */}
        <div className="p-6">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 bg-brand-gradient rounded-xl flex items-center justify-center text-white shadow-glow">
              <Mail size={20} />
            </div>
            <div>
              <h1 className="font-extrabold text-slate-900 leading-tight text-lg tracking-tight">
                Mail<span className="text-gradient">Mind</span>
              </h1>
              <p className="text-[11px] text-slate-500 font-medium">AI Email Automation</p>
            </div>
          </div>
        </div>

        {/* Nav */}
        <nav className="flex-1 px-3 space-y-1">
          <p className="px-3 pb-1 text-[10px] font-bold text-slate-400 uppercase tracking-wider">
            Workspace
          </p>
          {navItems.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              end={item.end}
              className={({ isActive }) =>
                `group flex items-center gap-3 px-3 py-2.5 rounded-xl text-sm font-semibold transition-all ${
                  isActive
                    ? "bg-brand-gradient text-white shadow-glow"
                    : "text-slate-600 hover:bg-white hover:text-brand-700"
                }`
              }
            >
              <item.icon size={18} />
              {item.label}
            </NavLink>
          ))}
        </nav>

        {/* AI badge footer */}
        <div className="p-4">
          <div className="rounded-2xl bg-gradient-to-br from-violet-50 to-fuchsia-50 border border-violet-200/60 p-4">
            <div className="flex items-center gap-2 mb-1">
              <div className="w-6 h-6 rounded-lg bg-gradient-to-br from-violet-500 to-fuchsia-500 flex items-center justify-center text-white">
                <Sparkles size={13} />
              </div>
              <span className="text-xs font-bold text-violet-700">AI Powered</span>
            </div>
            <p className="text-[11px] text-violet-600/80 leading-relaxed">
              Smart categorization, reply suggestions & natural-language search.
            </p>
          </div>
        </div>
      </aside>

      {/* Main content */}
      <main className="flex-1 overflow-x-hidden ml-64">
        <Outlet />
      </main>
    </div>
  );
}
