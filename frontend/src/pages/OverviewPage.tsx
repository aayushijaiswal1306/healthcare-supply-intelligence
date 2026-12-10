import React, { useEffect, useState } from "react";
import { Building2, Pill, Package, AlertTriangle, Clock, ArrowLeftRight, ShoppingCart, HeartPulse, Activity } from "lucide-react";
import { AreaChart, Area, XAxis, YAxis, Tooltip, ResponsiveContainer, BarChart, Bar, Cell } from "recharts";
import { fetchInsights, fetchFacilities } from "../services/api";
import { StatusBadge } from "../components/StatusBadge";

export const OverviewPage: React.FC = () => {
  const [insights, setInsights] = useState<any>(null);
  const [facilities, setFacilities] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([fetchInsights(), fetchFacilities()])
      .then(([ins, facs]) => {
        setInsights(ins);
        setFacilities(facs);
      })
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <div className="text-slate-400">Loading Healthcare Control Tower...</div>;
  if (!insights) return <div className="text-rose-400">Failed to load dashboard data.</div>;

  const kpis = insights.kpis;
  const topCards = [
    { label: "HEALTHCARE FACILITIES", value: kpis.total_facilities, trend: "+100% online", icon: Building2, border: "border-t-cyan-400", iconBg: "bg-cyan-500/20 text-cyan-400" },
    { label: "TOTAL INVENTORY UNITS", value: kpis.total_inventory_units.toLocaleString(), trend: `${kpis.medicines_monitored} medicines`, icon: Package, border: "border-t-emerald-400", iconBg: "bg-emerald-500/20 text-emerald-400" },
    { label: "HOSPITALS AT RISK", value: kpis.hospitals_at_risk, trend: "Needs attention", icon: AlertTriangle, border: "border-t-rose-400", iconBg: "bg-rose-500/20 text-rose-400" },
    { label: "NETWORK HEALTH SCORE", value: `${kpis.network_health_score}%`, trend: "Live Twin", icon: HeartPulse, border: "border-t-amber-400", iconBg: "bg-amber-500/20 text-amber-400" },
  ];

  const barColors = ["#06b6d4", "#10b981", "#f59e0b", "#3b82f6", "#a855f7", "#ec4899", "#14b8a6", "#f97316", "#6366f1", "#22d3ee", "#84cc16"];

  const statusCounts = {
    HEALTHY: facilities.filter((f) => f.status === "HEALTHY").length,
    SURPLUS: facilities.filter((f) => f.status === "SURPLUS").length,
    LOW: facilities.filter((f) => f.status === "LOW").length,
    CRITICAL: facilities.filter((f) => f.status === "CRITICAL").length,
  };

  return (
    <div className="space-y-6">
      {/* Executive Landing Hero with Sharp 3D Isometric Network Representation */}
      <div className="bg-[#0b1224] border border-slate-800/80 rounded-sm p-6 lg:p-8 grid grid-cols-1 lg:grid-cols-12 gap-8 items-center">
        <div className="lg:col-span-7 space-y-3">
          <span className="inline-flex items-center gap-2 px-3 py-1 rounded-sm bg-cyan-500/10 border border-cyan-500/40 text-xs font-semibold text-cyan-400">
            <Activity className="w-3.5 h-3.5" /> Healthcare Supply Chain Digital Twin
          </span>
          <h1 className="text-4xl lg:text-5xl font-extrabold tracking-tight text-white">
            MediTwin
          </h1>
          <p className="text-sm lg:text-base text-slate-300 leading-relaxed max-w-2xl">
            Predict essential medicine shortages before they happen. MediTwin creates a live virtual replica of your hospital supply network to simulate disruptions, optimize FEFO redistribution, and protect patient access.
          </p>
        </div>

        {/* Clean 3D Isometric Network Diagram */}
        <div className="lg:col-span-5 flex justify-center">
          <svg viewBox="0 0 320 220" className="w-full max-w-xs">
            {/* Top Isometric Layer: Regional Hubs */}
            <polygon points="160,20 270,65 160,110 50,65" fill="none" stroke="#06b6d4" strokeWidth="1.5" />
            <circle cx="160" cy="65" r="6" fill="#06b6d4" />
            <circle cx="105" cy="65" r="5" fill="#10b981" />
            <circle cx="215" cy="65" r="5" fill="#10b981" />
            <text x="160" y="14" textAnchor="middle" fill="#38bdf8" fontSize="9" fontWeight="700">REGIONAL HUBS</text>

            {/* Vertical Connectors */}
            <line x1="105" y1="70" x2="105" y2="125" stroke="#334155" strokeWidth="1.2" strokeDasharray="3,3" />
            <line x1="160" y1="71" x2="160" y2="125" stroke="#06b6d4" strokeWidth="1.5" />
            <line x1="215" y1="70" x2="215" y2="125" stroke="#334155" strokeWidth="1.2" strokeDasharray="3,3" />

            {/* Middle Isometric Layer: Hospital Network */}
            <polygon points="160,80 270,125 160,170 50,125" fill="none" stroke="#3b82f6" strokeWidth="1.5" />
            <circle cx="160" cy="125" r="6" fill="#3b82f6" />
            <circle cx="105" cy="125" r="5" fill="#f59e0b" />
            <circle cx="215" cy="125" r="5" fill="#f43f5e" />
            <text x="278" y="128" fill="#60a5fa" fontSize="9" fontWeight="700">HOSPITALS</text>

            {/* Bottom Isometric Layer: FEFO & Procurement */}
            <polygon points="160,135 270,180 160,215 50,180" fill="none" stroke="#10b981" strokeWidth="1.5" />
            <line x1="160" y1="131" x2="160" y2="178" stroke="#10b981" strokeWidth="1.5" />
            <circle cx="160" cy="178" r="5" fill="#10b981" />
            <text x="160" y="205" textAnchor="middle" fill="#34d399" fontSize="9" fontWeight="700">FEFO &amp; PROCUREMENT</text>
          </svg>
        </div>
      </div>

      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-xl font-bold text-white">Supply Chain Control Tower</h2>
          <p className="text-xs text-slate-400">Live metrics across {kpis.total_facilities} facilities and {kpis.medicines_monitored} essential medicines</p>
        </div>
      </div>

      {/* Top 4 KPI Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {topCards.map((c) => {
          const Icon = c.icon;
          return (
            <div key={c.label} className={`bg-[#0b1224] border border-slate-800/80 border-t-2 ${c.border} rounded-xl p-4 flex items-start justify-between shadow-lg`}>
              <div>
                <p className="text-[11px] font-semibold tracking-wider text-slate-400">{c.label}</p>
                <p className="text-2xl font-bold text-white mt-1.5">{c.value}</p>
                <p className="text-xs text-cyan-400 mt-1">{c.trend}</p>
              </div>
              <div className={`p-2.5 rounded-lg ${c.iconBg}`}>
                <Icon className="w-5 h-5" />
              </div>
            </div>
          );
        })}
      </div>

      {/* Charts Row */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
        <div className="bg-[#0b1224] border border-slate-800/80 rounded-xl p-5">
          <h3 className="text-sm font-semibold text-white mb-4">Facility Average Days of Cover</h3>
          <div className="h-60">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={facilities}>
                <XAxis dataKey="code" stroke="#64748b" fontSize={11} />
                <YAxis stroke="#64748b" fontSize={11} />
                <Tooltip
                  contentStyle={{ backgroundColor: "#0f172a", borderColor: "#334155", borderRadius: "8px", color: "#f8fafc" }}
                  itemStyle={{ color: "#f8fafc" }}
                  labelStyle={{ color: "#38bdf8", fontWeight: 600 }}
                />
                <Bar dataKey="avg_days_cover" radius={[6, 6, 0, 0]} barSize={22}>
                  {facilities.map((_, idx) => (
                    <Cell key={idx} fill={barColors[idx % barColors.length]} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="bg-[#0b1224] border border-slate-800/80 rounded-xl p-5">
          <h3 className="text-sm font-semibold text-white mb-4">14-Day Network Consumption Trend</h3>
          <div className="h-60">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={insights.consumption_trend}>
                <XAxis dataKey="date" stroke="#64748b" fontSize={11} />
                <YAxis stroke="#64748b" fontSize={11} />
                <Tooltip
                  contentStyle={{ backgroundColor: "#0f172a", borderColor: "#334155", borderRadius: "8px", color: "#f8fafc" }}
                  itemStyle={{ color: "#f8fafc" }}
                  labelStyle={{ color: "#38bdf8", fontWeight: 600 }}
                />
                <Area type="monotone" dataKey="quantity" stroke="#06b6d4" strokeWidth={2} fill="#06b6d4" fillOpacity={0.18} />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      {/* Ops Snapshot Bar */}
      <div className="bg-[#0b1224] border border-slate-800/80 rounded-xl p-4 flex flex-wrap items-center justify-between gap-4">
        <span className="text-sm font-semibold text-white">Ops Snapshot</span>
        <div className="flex flex-wrap gap-3">
          <div className="px-4 py-2 rounded-lg bg-cyan-500/15 border border-cyan-500/30 text-xs font-semibold text-cyan-300">
            Surplus Hubs: {statusCounts.SURPLUS}
          </div>
          <div className="px-4 py-2 rounded-lg bg-emerald-500/15 border border-emerald-500/30 text-xs font-semibold text-emerald-300">
            Healthy Facilities: {statusCounts.HEALTHY}
          </div>
          <div className="px-4 py-2 rounded-lg bg-amber-500/15 border border-amber-500/30 text-xs font-semibold text-amber-300">
            Low Stock: {statusCounts.LOW}
          </div>
          <div className="px-4 py-2 rounded-lg bg-rose-500/15 border border-rose-500/30 text-xs font-semibold text-rose-300">
            Critical Risk: {statusCounts.CRITICAL}
          </div>
          <div className="px-4 py-2 rounded-lg bg-indigo-500/15 border border-indigo-500/30 text-xs font-semibold text-indigo-300">
            Expiring (45d): {kpis.expiring_batches_count}
          </div>
          <div className="px-4 py-2 rounded-lg bg-purple-500/15 border border-purple-500/30 text-xs font-semibold text-purple-300">
            Procurement Needed: {kpis.procurement_recommendations}
          </div>
        </div>
      </div>

      {/* Bottom Grid: Highest-Risk Predictions + AI Decision Summary */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-5">
        <div className="lg:col-span-2 bg-[#0b1224] border border-slate-800/80 rounded-xl p-5">
          <h3 className="text-sm font-semibold text-white mb-4">Highest-Risk Stockout Predictions</h3>
          <div className="overflow-x-auto">
            <table className="w-full text-sm text-left">
              <thead className="text-xs text-slate-400 border-b border-slate-800">
                <tr>
                  <th className="pb-2">Facility</th>
                  <th className="pb-2">Medicine</th>
                  <th className="pb-2">Stock</th>
                  <th className="pb-2">Days Left</th>
                  <th className="pb-2">Risk</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/60">
                {insights.highest_risk_predictions.map((p: any) => (
                  <tr key={p.inventory_id}>
                    <td className="py-2.5 text-slate-200">{p.facility_name}</td>
                    <td className="py-2.5 text-slate-300">{p.medicine_name}</td>
                    <td className="py-2.5 text-slate-300">{p.current_stock}</td>
                    <td className="py-2.5 font-medium text-rose-300">{p.days_until_stockout}d</td>
                    <td className="py-2.5"><StatusBadge status={p.risk_category} /></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

        <div className="bg-[#0b1224] border border-slate-800/80 rounded-xl p-5 space-y-3">
          <h3 className="text-sm font-semibold text-white">AI Decision Summary & Alerts</h3>
          {insights.explanations.map((exp: string, i: number) => (
            <div key={i} className="p-3 rounded-lg bg-slate-900/80 border border-slate-800 text-xs text-slate-300">
              {exp}
            </div>
          ))}
          {insights.storage_alerts.length > 0 && (
            <div className="pt-2 border-t border-slate-800">
              <p className="text-xs font-semibold text-amber-400 mb-2">Cold-Chain Alerts</p>
              {insights.storage_alerts.map((a: any) => (
                <div key={a.id} className="text-xs text-slate-300 flex justify-between py-1">
                  <span>{a.facility_name}</span>
                  <span className="text-rose-400 font-medium">{a.current_temp_c}°C ({a.status})</span>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
