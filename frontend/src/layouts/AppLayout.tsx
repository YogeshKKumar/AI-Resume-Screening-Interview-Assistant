import { Bell, BriefcaseBusiness, Command, FileUp, History, Home, LineChart, LogOut, Moon, Search, Settings, Shield, Sparkles, Sun, Users, Zap } from "lucide-react";
import { NavLink, Outlet, useNavigate } from "react-router-dom";
import { useState } from "react";
import { useAuth } from "../store/auth";
import { GhostButton } from "../components/ui";

const nav = [
  ["Dashboard", "/", Home],
  ["Candidates", "/candidates", Users],
  ["Upload Resume", "/upload", FileUp],
  ["Jobs", "/jobs", BriefcaseBusiness],
  ["AI Match", "/ai-match", Sparkles],
  ["Analytics", "/analytics", LineChart],
  ["History", "/history", History],
  ["Users", "/users", Shield],
  ["Settings", "/settings", Settings]
] as const;

export function AppLayout() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const [dark, setDark] = useState(true);
  const toggle = () => {
    setDark(!dark);
    document.documentElement.classList.toggle("dark", !dark);
  };

  return (
    <div className="premium-shell min-h-screen text-slate-100">
      <aside className="fixed inset-y-0 left-0 z-20 hidden w-72 border-r border-white/10 bg-slate-950/72 p-4 shadow-2xl shadow-black/30 backdrop-blur-2xl lg:block">
        <div className="mb-7 flex items-center gap-3 px-2">
          <div className="grid size-11 place-items-center rounded-lg bg-gradient-to-br from-cyan-300 via-blue-500 to-orange-400 text-white shadow-lg shadow-cyan-500/20">
            <Sparkles size={21} />
          </div>
          <div>
            <div className="text-base font-semibold tracking-wide">HireMind AI</div>
            <div className="text-xs text-cyan-100/60">Recruiting intelligence OS</div>
          </div>
        </div>

        <div className="mb-5 rounded-lg border border-cyan-300/15 bg-cyan-300/10 p-3">
          <div className="flex items-center gap-2 text-xs font-medium text-cyan-100"><Zap size={14} /> AI pipeline live</div>
          <div className="mt-2 h-1.5 overflow-hidden rounded-full bg-slate-800">
            <div className="h-full w-3/4 rounded-full bg-gradient-to-r from-cyan-300 via-blue-400 to-orange-300" />
          </div>
        </div>

        <nav className="space-y-1">
          {nav.map(([label, to, Icon]) => (
            <NavLink
              key={to}
              to={to}
              className={({ isActive }) =>
                `group flex items-center gap-3 rounded-md px-3 py-2.5 text-sm transition ${
                  isActive
                    ? "bg-white text-slate-950 shadow-lg shadow-cyan-500/10"
                    : "text-slate-300 hover:bg-white/10 hover:text-white"
                }`
              }
            >
              <Icon size={18} className="transition group-hover:scale-110" />
              {label}
            </NavLink>
          ))}
        </nav>
      </aside>

      <div className="lg:pl-72">
        <header className="sticky top-0 z-10 flex h-16 items-center justify-between border-b border-white/10 bg-slate-950/58 px-4 backdrop-blur-2xl">
          <div className="input-glow flex min-w-0 items-center gap-3 rounded-lg border border-white/12 bg-white/8 px-3 py-2 text-sm text-slate-300 shadow-inner shadow-white/5 sm:w-[460px]">
            <Search size={16} className="text-cyan-200" />
            <span className="hidden sm:inline">Search candidates, jobs, skills, reports</span>
            <Command size={14} className="ml-auto text-slate-500" />
          </div>
          <div className="flex items-center gap-2">
            <GhostButton onClick={toggle} aria-label="Toggle theme" className="text-slate-100 hover:bg-white/10">{dark ? <Sun size={18} /> : <Moon size={18} />}</GhostButton>
            <GhostButton aria-label="Notifications" className="text-slate-100 hover:bg-white/10"><Bell size={18} /></GhostButton>
            <div className="hidden text-right text-sm sm:block">
              <div className="font-medium text-white">{user?.full_name ?? "Admin User"}</div>
              <div className="text-xs capitalize text-cyan-100/60">{user?.role ?? "admin"}</div>
            </div>
            <GhostButton onClick={() => { logout(); navigate("/login"); }} aria-label="Logout" className="text-slate-100 hover:bg-white/10"><LogOut size={18} /></GhostButton>
          </div>
        </header>
        <main className="mx-auto max-w-7xl p-4 sm:p-6"><Outlet /></main>
      </div>
    </div>
  );
}
