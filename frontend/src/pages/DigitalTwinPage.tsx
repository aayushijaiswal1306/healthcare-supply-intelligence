import React, { useEffect, useState } from "react";
import { Play, RotateCcw, ShieldCheck, Zap, AlertTriangle } from "lucide-react";
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Legend } from "recharts";
import {
  fetchFacilities,
  fetchRoutes,
  fetchMedicines,
  fetchInsights,
  runSimulation,
  compareScenarios,
  resetSimulation,
  generateRedistribution,
} from "../services/api";
import { StatusBadge } from "../components/StatusBadge";

export const DigitalTwinPage: React.FC = () => {
  const [facilities, setFacilities] = useState<any[]>([]);
  const [routes, setRoutes] = useState<any[]>([]);
  const [medicines, setMedicines] = useState<any[]>([]);
  const [alerts, setAlerts] = useState<any[]>([]);

  const [duration, setDuration] = useState(30);
  const [demandIncrease, setDemandIncrease] = useState(75);
  const [supplierDelay, setSupplierDelay] = useState(9);
  const [blockedRouteId, setBlockedRouteId] = useState<number | "">("");
  const [outbreakMedId, setOutbreakMedId] = useState<number | "">("");
  const [outbreakMult, setOutbreakMult] = useState(1.5);

  const [simResult, setSimResult] = useState<any>(null);
  const [comparison, setComparison] = useState<any[]>([]);
  const [recoveryProps, setRecoveryProps] = useState<any[]>([]);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    fetchFacilities().then(setFacilities);
    fetchRoutes().then((r) => {
      setRoutes(r);
      if (r.length > 0) setBlockedRouteId(r[0].id);
    });
    fetchMedicines().then(setMedicines);
    fetchInsights().then((ins) => setAlerts(ins.highest_risk_predictions || []));
  }, []);

  const blockedIds = blockedRouteId ? [Number(blockedRouteId)] : [];
  const outbreakIds = outbreakMedId ? [Number(outbreakMedId)] : [];

  const handleRunDisrupted = async () => {
    setLoading(true);
    try {
      const res = await runSimulation({
        name: "Disrupted Network Simulation",
        scenario_type: "DISRUPTED",
        duration_days: duration,
        demand_increase_pct: demandIncrease,
        supplier_delay_days: supplierDelay,
        blocked_route_ids: blockedIds,
        outbreak_medicine_ids: outbreakIds,
        outbreak_multiplier: outbreakMedId ? outbreakMult : 1.0,
      });
      setSimResult(res);
    } finally {
      setLoading(false);
    }
  };

  const handleGenerateRecovery = async () => {
    setLoading(true);
    try {
      const res = await generateRedistribution(1 + demandIncrease / 100, blockedIds);
      setRecoveryProps(res.proposals || []);
    } finally {
      setLoading(false);
    }
  };

  const handleCompareAll = async () => {
    setLoading(true);
    try {
      const res = await compareScenarios({
        duration_days: duration,
        demand_increase_pct: demandIncrease,
        supplier_delay_days: supplierDelay,
        blocked_route_ids: blockedIds,
        outbreak_medicine_ids: outbreakIds,
        outbreak_multiplier: outbreakMedId ? outbreakMult : 1.0,
      });
      setComparison(res.scenarios || []);
    } finally {
      setLoading(false);
    }
  };

  const handleReset = async () => {
    await resetSimulation();
    setSimResult(null);
    setComparison([]);
    setRecoveryProps([]);
  };

  // Position nodes in 3 tiers for the Digital Twin SVG graph
  const hubs = facilities.filter((f) => f.facility_type === "Regional Hub");
  const tertiary = facilities.filter((f) => f.facility_type === "Tertiary Hospital");
  const others = facilities.filter((f) => f.facility_type !== "Regional Hub" && f.facility_type !== "Tertiary Hospital");

  const nodePos: Record<number, { x: number; y: number; color: string }> = {};
  hubs.forEach((f, i) => {
    nodePos[f.id] = { x: 180 + i * 240, y: 45, color: "#10b981" };
  });
  tertiary.forEach((f, i) => {
    nodePos[f.id] = { x: 100 + i * 135, y: 145, color: "#3b82f6" };
  });
  others.forEach((f, i) => {
    nodePos[f.id] = { x: 80 + i * 115, y: 245, color: "#a855f7" };
  });

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <p className="text-xs text-slate-400">Overview / <span className="text-cyan-400">Digital Twin</span></p>
          <h2 className="text-2xl font-bold text-white">Digital Twin</h2>
          <p className="text-xs text-slate-400">Real-time supply chain network, disruption simulation, and recovery visualization</p>
        </div>
        <button
          onClick={handleReset}
          className="flex items-center gap-2 px-3 py-2 rounded-lg bg-slate-800 hover:bg-slate-700 text-xs font-medium text-slate-300 cursor-pointer"
        >
          <RotateCcw className="w-4 h-4" /> Reset Simulation
        </button>
      </div>

      {/* 3-Column Digital Twin Network View */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-4">
        {/* Left: Business & Disruption Timeline */}
        <div className="lg:col-span-3 bg-[#0b1224] border border-slate-800/80 rounded-xl p-4 space-y-3">
          <h3 className="text-sm font-semibold text-white">Business & Twin Timeline</h3>
          <div className="space-y-2.5 max-h-72 overflow-y-auto pr-1">
            <div className="p-2.5 rounded-lg bg-slate-900/90 border border-slate-800 text-xs">
              <div className="flex items-center gap-2 font-semibold text-cyan-300">
                <span className="w-2 h-2 rounded-full bg-cyan-400" />
                Baseline Network Snapshot
              </div>
              <p className="text-slate-400 mt-1">{facilities.length} facilities • {routes.length} active routes</p>
            </div>
            <div className="p-2.5 rounded-lg bg-slate-900/90 border border-slate-800 text-xs">
              <div className="flex items-center gap-2 font-semibold text-amber-300">
                <span className="w-2 h-2 rounded-full bg-amber-400" />
                Demand Surge (+{demandIncrease}%)
              </div>
              <p className="text-slate-400 mt-1">Applied across {duration}-day horizon</p>
            </div>
            <div className="p-2.5 rounded-lg bg-slate-900/90 border border-slate-800 text-xs">
              <div className="flex items-center gap-2 font-semibold text-rose-300">
                <span className="w-2 h-2 rounded-full bg-rose-400" />
                Supplier Delay (+{supplierDelay}d)
              </div>
              <p className="text-slate-400 mt-1">Incoming POs shifted by {supplierDelay} days</p>
            </div>
            {recoveryProps.slice(0, 3).map((p, idx) => (
              <div key={idx} className="p-2.5 rounded-lg bg-slate-900/90 border border-emerald-500/30 text-xs">
                <div className="flex items-center gap-2 font-semibold text-emerald-300">
                  <span className="w-2 h-2 rounded-full bg-emerald-400" />
                  Transfer: {p.medicine_name}
                </div>
                <p className="text-slate-400 mt-1">{p.donor_facility_name.split(" ")[0]} → {p.recipient_facility_name.split(" ")[0]} ({p.quantity} units)</p>
              </div>
            ))}
          </div>
        </div>

        {/* Center: Physical Network Graph */}
        <div className="lg:col-span-6 bg-[#0b1224] border border-slate-800/80 rounded-xl p-4 flex flex-col justify-between">
          <div className="flex items-center justify-between mb-2">
            <span className="text-xs font-semibold text-emerald-400 border-b-2 border-emerald-400 pb-1">Physical Network</span>
            <span className="text-[11px] text-slate-400">Green: Active • Red Dashed: Blocked</span>
          </div>
          <svg viewBox="0 0 640 290" className="w-full h-64 bg-[#070d1b] rounded-lg border border-slate-800/60">
            {routes.map((r) => {
              const s = nodePos[r.source_facility_id];
              const t = nodePos[r.target_facility_id];
              if (!s || !t) return null;
              const isBlocked = r.id === Number(blockedRouteId) || r.is_blocked;
              return (
                <line
                  key={r.id}
                  x1={s.x}
                  y1={s.y}
                  x2={t.x}
                  y2={t.y}
                  stroke={isBlocked ? "#f43f5e" : "#10b981"}
                  strokeWidth={isBlocked ? 2.5 : 1.3}
                  strokeDasharray={isBlocked ? "5,5" : undefined}
                  strokeOpacity={isBlocked ? 0.95 : 0.45}
                />
              );
            })}
            {facilities.map((f) => {
              const pos = nodePos[f.id];
              if (!pos) return null;
              return (
                <g key={f.id}>
                  <circle cx={pos.x} cy={pos.y} r={9} fill={pos.color} stroke="#0f172a" strokeWidth={2} />
                  <text x={pos.x} y={pos.y + 20} textAnchor="middle" fill="#cbd5e1" fontSize="9" fontWeight="600">
                    {f.code}
                  </text>
                </g>
              );
            })}
          </svg>
          <div className="flex flex-wrap gap-4 mt-2 text-[11px] text-slate-300">
            <span className="flex items-center gap-1.5"><span className="w-2.5 h-2.5 rounded-full bg-emerald-500" /> Regional Hub</span>
            <span className="flex items-center gap-1.5"><span className="w-2.5 h-2.5 rounded-full bg-blue-500" /> Tertiary Hospital</span>
            <span className="flex items-center gap-1.5"><span className="w-2.5 h-2.5 rounded-full bg-purple-500" /> District / Clinic</span>
          </div>
        </div>

        {/* Right: Active Exceptions */}
        <div className="lg:col-span-3 bg-[#0b1224] border border-slate-800/80 rounded-xl p-4 space-y-3">
          <div className="flex items-center justify-between">
            <h3 className="text-sm font-semibold text-white">Active Exceptions</h3>
            <span className="px-2 py-0.5 rounded-full bg-rose-500/20 text-rose-300 text-xs font-bold">{alerts.length}</span>
          </div>
          <div className="space-y-2.5 max-h-72 overflow-y-auto pr-1">
            {alerts.slice(0, 5).map((a) => (
              <div key={a.inventory_id} className="p-2.5 rounded-lg bg-slate-900/90 border border-rose-500/25 text-xs">
                <div className="flex items-center justify-between">
                  <span className="font-semibold text-white flex items-center gap-1">
                    <AlertTriangle className="w-3.5 h-3.5 text-rose-400" />
                    {a.facility_name.split(" ")[0]}
                  </span>
                  <StatusBadge status={a.risk_category} />
                </div>
                <p className="text-slate-300 mt-1">{a.medicine_name}</p>
                <p className="text-rose-300 text-[11px] mt-0.5">Stockout in {a.days_until_stockout} days</p>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Disruption Controls */}
      <div className="bg-[#0b1224] border border-slate-800/80 rounded-xl p-5 grid grid-cols-1 md:grid-cols-3 lg:grid-cols-6 gap-4">
        <div>
          <label className="block text-xs text-slate-400 mb-1">Duration (Days)</label>
          <input type="number" value={duration} onChange={(e) => setDuration(Number(e.target.value))} className="w-full bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-sm text-white" />
        </div>
        <div>
          <label className="block text-xs text-slate-400 mb-1">Demand Surge (%)</label>
          <input type="number" value={demandIncrease} onChange={(e) => setDemandIncrease(Number(e.target.value))} className="w-full bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-sm text-white" />
        </div>
        <div>
          <label className="block text-xs text-slate-400 mb-1">Supplier Delay (Days)</label>
          <input type="number" value={supplierDelay} onChange={(e) => setSupplierDelay(Number(e.target.value))} className="w-full bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-sm text-white" />
        </div>
        <div>
          <label className="block text-xs text-slate-400 mb-1">Blocked Route</label>
          <select value={blockedRouteId} onChange={(e) => setBlockedRouteId(e.target.value ? Number(e.target.value) : "")} className="w-full bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-sm text-white">
            <option value="">None</option>
            {routes.map((r) => (
              <option key={r.id} value={r.id}>{r.source_name.split(" ")[0]} ↔ {r.target_name.split(" ")[0]}</option>
            ))}
          </select>
        </div>
        <div>
          <label className="block text-xs text-slate-400 mb-1">Outbreak Medicine</label>
          <select value={outbreakMedId} onChange={(e) => setOutbreakMedId(e.target.value ? Number(e.target.value) : "")} className="w-full bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-sm text-white">
            <option value="">None</option>
            {medicines.map((m) => (
              <option key={m.id} value={m.id}>{m.name}</option>
            ))}
          </select>
        </div>
        <div>
          <label className="block text-xs text-slate-400 mb-1">Outbreak Multiplier</label>
          <input type="number" step="0.1" min="1" max="5" value={outbreakMult} onChange={(e) => setOutbreakMult(Number(e.target.value))} className="w-full bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-sm text-white" />
        </div>
      </div>

      {/* Action Buttons */}
      <div className="flex flex-wrap gap-3">
        <button onClick={handleRunDisrupted} disabled={loading} className="flex items-center gap-2 px-4 py-2.5 rounded-lg bg-rose-600 hover:bg-rose-500 text-sm font-semibold text-white cursor-pointer disabled:opacity-50">
          <Play className="w-4 h-4" /> Run Disrupted Simulation
        </button>
        <button onClick={handleGenerateRecovery} disabled={loading} className="flex items-center gap-2 px-4 py-2.5 rounded-lg bg-cyan-600 hover:bg-cyan-500 text-sm font-semibold text-white cursor-pointer disabled:opacity-50">
          <Zap className="w-4 h-4" /> Generate Recovery Plan
        </button>
        <button onClick={handleCompareAll} disabled={loading} className="flex items-center gap-2 px-4 py-2.5 rounded-lg bg-emerald-600 hover:bg-emerald-500 text-sm font-semibold text-white cursor-pointer disabled:opacity-50">
          <ShieldCheck className="w-4 h-4" /> Compare Baseline vs Disrupted vs Recovered
        </button>
      </div>

      {simResult && (
        <div className="bg-[#0b1224] border border-slate-800/80 rounded-xl p-5 space-y-4">
          <div className="flex items-center justify-between">
            <h3 className="text-base font-semibold text-white">{simResult.name}</h3>
            <StatusBadge status={simResult.stockout_events > 0 ? "CRITICAL" : "HEALTHY"} />
          </div>
          <p className="text-sm text-slate-300 bg-slate-900/80 p-3 rounded-lg border border-slate-800">{simResult.explanation}</p>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4 text-center">
            <div className="p-3 bg-slate-900 rounded-lg">
              <p className="text-xs text-slate-400">Stockout Events</p>
              <p className="text-xl font-bold text-rose-400">{simResult.stockout_events}</p>
            </div>
            <div className="p-3 bg-slate-900 rounded-lg">
              <p className="text-xs text-slate-400">Unmet Demand</p>
              <p className="text-xl font-bold text-amber-400">{simResult.total_unmet_demand.toLocaleString()}</p>
            </div>
            <div className="p-3 bg-slate-900 rounded-lg">
              <p className="text-xs text-slate-400">Hospitals at Risk</p>
              <p className="text-xl font-bold text-orange-400">{simResult.hospitals_at_risk}</p>
            </div>
            <div className="p-3 bg-slate-900 rounded-lg">
              <p className="text-xs text-slate-400">Expired Units</p>
              <p className="text-xl font-bold text-cyan-400">{simResult.expired_quantity}</p>
            </div>
          </div>
        </div>
      )}

      {comparison.length > 0 && (
        <div className="bg-[#0b1224] border border-slate-800/80 rounded-xl p-5 space-y-5">
          <h3 className="text-base font-semibold text-white">Scenario Comparison: Baseline vs Disrupted vs Recovery</h3>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={comparison}>
                <XAxis dataKey="name" stroke="#64748b" fontSize={11} />
                <YAxis stroke="#64748b" fontSize={11} />
                <Tooltip contentStyle={{ backgroundColor: "#0f172a", borderColor: "#334155" }} />
                <Legend />
                <Bar dataKey="total_unmet_demand" name="Unmet Demand" fill="#f43f5e" radius={[4, 4, 0, 0]} />
                <Bar dataKey="stockout_events" name="Stockout Events" fill="#f59e0b" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
          <div className="overflow-x-auto">
            <table className="w-full text-sm text-left">
              <thead className="text-xs text-slate-400 border-b border-slate-800">
                <tr>
                  <th className="pb-2">Scenario</th>
                  <th className="pb-2">Stockout Events</th>
                  <th className="pb-2">Unmet Demand</th>
                  <th className="pb-2">Hospitals at Risk</th>
                  <th className="pb-2">Procurement Qty</th>
                  <th className="pb-2">Utilisation</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/60">
                {comparison.map((c) => (
                  <tr key={c.name}>
                    <td className="py-2.5 font-medium text-white">{c.name}</td>
                    <td className="py-2.5 text-slate-300">{c.stockout_events}</td>
                    <td className="py-2.5 text-rose-300">{c.total_unmet_demand.toLocaleString()}</td>
                    <td className="py-2.5 text-slate-300">{c.hospitals_at_risk}</td>
                    <td className="py-2.5 text-cyan-300">{c.procurement_required_qty.toLocaleString()}</td>
                    <td className="py-2.5 text-emerald-300">{c.inventory_utilisation_pct}%</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
};
