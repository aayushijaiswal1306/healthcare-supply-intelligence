import React, { useState } from "react";
import { NavLink, Outlet } from "react-router-dom";
import {
  LayoutDashboard,
  Cpu,
  Package,
  TrendingUp,
  ArrowLeftRight,
  Clock,
  ShoppingCart,
  MapPin,
  Brain,
  Building2,
  RotateCcw,
  Activity,
  Sun,
  Moon,
} from "lucide-react";
import { resetDemoData } from "../services/api";

const NAV_ITEMS = [
  { to: "/", label: "Overview", icon: LayoutDashboard },
  { to: "/digital-twin", label: "Digital Twin", icon: Cpu },
  { to: "/inventory", label: "Inventory", icon: Package },
  { to: "/predictions", label: "Predictions", icon: TrendingUp },
  { to: "/redistribution", label: "Redistribution", icon: ArrowLeftRight },
  { to: "/expiry-rescue", label: "Expiry Rescue", icon: Clock },
  { to: "/procurement", label: "Procurement", icon: ShoppingCart },
  { to: "/network", label: "Network Intelligence", icon: MapPin },
  { to: "/insights", label: "AI Insights", icon: Brain },
  { to: "/hospitals", label: "Hospital Details", icon: Building2 },
];

export const ControlTowerLayout: React.FC = () => {
  const [resetting, setResetting] = useState(false);
  const [isDark, setIsDark] = useState(true);

  const handleReset = async () => {
    if (!confirm("Reset all demo data to initial state?")) return;
    setResetting(true);
    try {
      await resetDemoData();
      window.location.reload();
    } finally {
      setResetting(false);
    }
  };

  return (
    <div className={`min-h-screen flex transition-colors ${isDark ? "theme-dark" : "theme-light"}`}>
      <aside className={`w-64 border-r flex flex-col shrink-0 transition-colors ${isDark ? "bg-[#0b1224] border-slate-800/80" : "bg-white border-slate-200"}`}>
        <div className="p-5 border-b border-slate-800/80 flex items-center gap-3">
          <div className="w-9 h-9 rounded-lg bg-gradient-to-br from-cyan-500 to-teal-500 flex items-center justify-center shadow-lg shadow-cyan-500/20">
            <Activity className="w-5 h-5 text-slate-950" />
          </div>
          <div>
            <h1 className="font-bold text-base tracking-tight text-white">MediTwin</h1>
            <p className="text-[11px] text-cyan-500 font-medium">Supply Intelligence</p>
          </div>
        </div>

        <nav className="flex-1 p-3 space-y-1 overflow-y-auto">
          {NAV_ITEMS.map(({ to, label, icon: Icon }) => (
            <NavLink
              key={to}
              to={to}
              end={to === "/"}
              className={({ isActive }) =>
                `flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-colors ${
                  isActive
                    ? "bg-cyan-500/15 text-cyan-400 border border-cyan-500/30"
                    : isDark
                    ? "text-slate-400 hover:text-slate-200 hover:bg-slate-800/50"
                    : "text-slate-600 hover:text-slate-900 hover:bg-slate-100"
                }`
              }
            >
              <Icon className="w-4 h-4 shrink-0" />
              <span>{label}</span>
            </NavLink>
          ))}
        </nav>

        <div className="p-4 border-t border-slate-800/80">
          <button
            onClick={handleReset}
            disabled={resetting}
            className="w-full flex items-center justify-center gap-2 px-3 py-2 rounded-lg bg-slate-800 hover:bg-slate-700 text-xs font-medium text-slate-200 transition-colors cursor-pointer disabled:opacity-50"
          >
            <RotateCcw className="w-3.5 h-3.5" />
            {resetting ? "Resetting..." : "Reset Demo Data"}
          </button>
        </div>
      </aside>

      <div className="flex-1 flex flex-col min-w-0">
        {/* Top Header Bar with Theme Switch at Top Right */}
        <header className={`h-14 border-b px-6 flex items-center justify-between shrink-0 ${isDark ? "bg-[#0b1224]/80 border-slate-800/80" : "bg-white border-slate-200"}`}>
          <div className="text-xs font-medium text-slate-400">
            Healthcare Supply Chain Control Tower
          </div>
          <button
            onClick={() => setIsDark((prev) => !prev)}
            className={`flex items-center gap-2 px-3 py-1.5 rounded-lg border text-xs font-semibold transition-colors cursor-pointer ${
              isDark
                ? "bg-slate-800/80 hover:bg-slate-700 border-slate-700 text-slate-200"
                : "bg-slate-100 hover:bg-slate-200 border-slate-300 text-slate-800"
            }`}
          >
            {isDark ? <Sun className="w-3.5 h-3.5 text-amber-400" /> : <Moon className="w-3.5 h-3.5 text-indigo-600" />}
            {isDark ? "Light Mode" : "Dark Mode"}
          </button>
        </header>

        <main className="flex-1 overflow-y-auto p-6 lg:p-8">
          <Outlet />
        </main>
      </div>
    </div>
  );
};
