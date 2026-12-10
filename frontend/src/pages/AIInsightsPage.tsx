import React, { useEffect, useState } from "react";
import { Brain, ShieldAlert, TrendingDown, Cpu } from "lucide-react";
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Cell } from "recharts";
import { fetchInsights, fetchPredictions } from "../services/api";
import { StatusBadge } from "../components/StatusBadge";

export const AIInsightsPage: React.FC = () => {
  const [insights, setInsights] = useState<any>(null);
  const [predictions, setPredictions] = useState<any[]>([]);

  useEffect(() => {
    fetchInsights().then(setInsights);
    fetchPredictions().then(setPredictions);
  }, []);

  if (!insights) return <div className="text-slate-400">Loading AI Decision Assistant...</div>;

  const criticalCount = predictions.filter((p) => p.risk_category === "CRITICAL").length;
  const highCount = predictions.filter((p) => p.risk_category === "HIGH").length;
  const topRisks = predictions.slice(0, 8).map((p) => ({
    label: `${p.facility_name.split(" ")[0]} • ${p.medicine_name.split(" ")[0]}`,
    daysLeft: p.days_until_stockout,
    dailyDemand: p.forecast_daily_consumption,
    risk: p.risk_category,
  }));

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div className="flex items-center gap-3">
          <div className="p-2 rounded-sm bg-cyan-500/15 border border-cyan-500/40">
            <Brain className="w-7 h-7 text-cyan-400 animate-pulse" />
          </div>
          <div>
            <h2 className="text-2xl font-bold text-white">Explainable AI Decision Assistant</h2>
            <p className="text-sm text-slate-400">Data-grounded statistical analysis, risk attribution, and automated reasoning.</p>
          </div>
        </div>
        <div className="flex items-center gap-2 px-3 py-1.5 rounded-sm bg-emerald-500/10 border border-emerald-500/30 text-xs font-semibold text-emerald-400">
          <span className="w-2 h-2 rounded-full bg-emerald-400 animate-ping" />
          <span>AI Engine Active • {predictions.length} Models Evaluated</span>
        </div>
      </div>

      {/* Animated AI Research & Analysis Pipeline */}
      <div className="bg-[#0b1224] border border-slate-800/80 rounded-sm p-4 grid grid-cols-1 md:grid-cols-3 gap-4">
        {[
          { label: "Time-Series Demand & Trend Scan", pct: "100%", color: "bg-cyan-500" },
          { label: "FEFO Batch Expiry & Wastage Audit", pct: "100%", color: "bg-emerald-500" },
          { label: "Multi-Hospital Risk Attribution", pct: "100%", color: "bg-amber-500" },
        ].map((step) => (
          <div key={step.label} className="space-y-1.5">
            <div className="flex justify-between text-xs">
              <span className="text-slate-300 font-medium">{step.label}</span>
              <span className="text-cyan-400 font-bold">{step.pct}</span>
            </div>
            <div className="w-full h-1.5 bg-slate-800 rounded-sm overflow-hidden">
              <div className={`h-full ${step.color} animate-pulse`} style={{ width: step.pct }} />
            </div>
          </div>
        ))}
      </div>

      {/* 3D-Perspective Analytical Summary */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-5" style={{ perspective: "1000px" }}>
        <div
          className="bg-[#0b1224] border border-slate-800/80 rounded-sm p-5 transition-transform duration-300 hover:scale-[1.02]"
          style={{ transform: "rotateX(4deg) rotateY(-3deg)" }}
        >
          <div className="flex items-center justify-between">
            <span className="text-xs font-bold uppercase tracking-wider text-rose-400">Critical Stockout Alerts</span>
            <ShieldAlert className="w-5 h-5 text-rose-400" />
          </div>
          <p className="text-3xl font-extrabold text-white mt-2">{criticalCount}</p>
          <p className="text-xs text-slate-400 mt-1">Items with ≤ 5 days of cover remaining</p>
        </div>

        <div
          className="bg-[#0b1224] border border-slate-800/80 rounded-sm p-5 transition-transform duration-300 hover:scale-[1.02]"
          style={{ transform: "rotateX(4deg)" }}
        >
          <div className="flex items-center justify-between">
            <span className="text-xs font-bold uppercase tracking-wider text-amber-400">High-Risk Watchlist</span>
            <TrendingDown className="w-5 h-5 text-amber-400" />
          </div>
          <p className="text-3xl font-extrabold text-white mt-2">{highCount}</p>
          <p className="text-xs text-slate-400 mt-1">Items with 6–10 days of cover remaining</p>
        </div>

        <div
          className="bg-[#0b1224] border border-slate-800/80 rounded-sm p-5 transition-transform duration-300 hover:scale-[1.02]"
          style={{ transform: "rotateX(4deg) rotateY(3deg)" }}
        >
          <div className="flex items-center justify-between">
            <span className="text-xs font-bold uppercase tracking-wider text-cyan-400">Network Health Index</span>
            <Cpu className="w-5 h-5 text-cyan-400" />
          </div>
          <p className="text-3xl font-extrabold text-white mt-2">{insights.kpis.network_health_score}%</p>
          <p className="text-xs text-slate-400 mt-1">Computed from live inventory &amp; expiry telemetry</p>
        </div>
      </div>

      {/* Analytical Chart */}
      <div className="bg-[#0b1224] border border-slate-800/80 rounded-sm p-5">
        <h3 className="text-base font-semibold text-white mb-4">AI Stockout Horizon Analysis (Days Remaining — Top 8 At-Risk)</h3>
        <div className="h-64">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={topRisks}>
              <XAxis dataKey="label" stroke="#64748b" fontSize={11} />
              <YAxis stroke="#64748b" fontSize={11} />
              <Tooltip
                contentStyle={{ backgroundColor: "#0f172a", borderColor: "#334155", borderRadius: "4px", color: "#f8fafc" }}
                itemStyle={{ color: "#f8fafc" }}
                labelStyle={{ color: "#38bdf8", fontWeight: 600 }}
              />
              <Bar dataKey="daysLeft" name="Days Until Stockout" radius={[2, 2, 0, 0]} barSize={28}>
                {topRisks.map((entry, idx) => (
                  <Cell key={idx} fill={entry.risk === "CRITICAL" ? "#f43f5e" : "#f59e0b"} />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        {insights.explanations.map((exp: string, i: number) => (
          <div key={i} className="bg-[#0b1224] border border-cyan-500/30 rounded-sm p-4 text-sm text-slate-200">
            {exp}
          </div>
        ))}
      </div>

      <div className="bg-[#0b1224] border border-slate-800/80 rounded-sm p-5 space-y-3">
        <h3 className="text-base font-semibold text-white">Why Shortages Are Predicted (Top Critical Cases)</h3>
        {predictions.slice(0, 8).map((p) => (
          <div key={p.inventory_id} className="p-3.5 rounded-sm bg-slate-900/80 border border-slate-800 flex flex-wrap items-center justify-between gap-2">
            <div>
              <p className="text-sm font-semibold text-white">
                {p.facility_name} — <span className="text-cyan-300">{p.medicine_name}</span>
              </p>
              <p className="text-xs text-slate-400 mt-1">{p.reason}</p>
            </div>
            <StatusBadge status={p.risk_category} />
          </div>
        ))}
      </div>
    </div>
  );
};
