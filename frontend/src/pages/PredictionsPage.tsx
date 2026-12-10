import React, { useEffect, useState } from "react";
import { Play } from "lucide-react";
import { fetchPredictions, runPredictions, fetchMedicines } from "../services/api";
import { StatusBadge } from "../components/StatusBadge";

export const PredictionsPage: React.FC = () => {
  const [predictions, setPredictions] = useState<any[]>([]);
  const [medicines, setMedicines] = useState<any[]>([]);
  const [outbreakMed, setOutbreakMed] = useState<string>("");
  const [multiplier, setMultiplier] = useState<number>(1.8);

  useEffect(() => {
    fetchPredictions().then(setPredictions);
    fetchMedicines().then(setMedicines);
  }, []);

  const handleRunOutbreak = async () => {
    const res = await runPredictions({
      outbreak_medicine_ids: outbreakMed ? [Number(outbreakMed)] : [],
      outbreak_multiplier: outbreakMed ? multiplier : 1.0,
      horizon_days: 30,
    });
    setPredictions(res);
  };

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-white">Predictive Stockout Intelligence</h2>
        <p className="text-sm text-slate-400">Trend-adjusted statistical forecasting with uncertainty ranges and outbreak simulation.</p>
      </div>

      <div className="bg-[#0b1224] border border-slate-800/80 rounded-xl p-4 flex flex-wrap items-end gap-4">
        <div>
          <label className="block text-xs text-slate-400 mb-1">Simulated Outbreak Medicine</label>
          <select
            value={outbreakMed}
            onChange={(e) => setOutbreakMed(e.target.value)}
            className="bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-sm text-white"
          >
            <option value="">None (Normal Forecast)</option>
            {medicines.map((m) => (
              <option key={m.id} value={m.id}>{m.name}</option>
            ))}
          </select>
        </div>
        <div>
          <label className="block text-xs text-slate-400 mb-1">Demand Multiplier</label>
          <input
            type="number"
            step="0.1"
            min="1"
            max="5"
            value={multiplier}
            onChange={(e) => setMultiplier(Number(e.target.value))}
            className="bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-sm text-white w-28"
          />
        </div>
        <button
          onClick={handleRunOutbreak}
          className="flex items-center gap-2 px-4 py-2 rounded-lg bg-cyan-600 hover:bg-cyan-500 text-sm font-semibold text-white cursor-pointer"
        >
          <Play className="w-4 h-4" /> Run Forecast
        </button>
      </div>

      <div className="bg-[#0b1224] border border-slate-800/80 rounded-xl p-5 overflow-x-auto">
        <table className="w-full text-sm text-left">
          <thead className="text-xs text-slate-400 border-b border-slate-800">
            <tr>
              <th className="pb-2">Facility</th>
              <th className="pb-2">Medicine</th>
              <th className="pb-2">Forecast/Day</th>
              <th className="pb-2">Uncertainty</th>
              <th className="pb-2">Days Left</th>
              <th className="pb-2">Risk</th>
              <th className="pb-2">Reason</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-800/60">
            {predictions.slice(0, 40).map((p) => (
              <tr key={p.inventory_id}>
                <td className="py-2.5 text-slate-200">{p.facility_name}</td>
                <td className="py-2.5 text-slate-300">
                  {p.medicine_name} {p.is_outbreak_simulated && <span className="text-[10px] text-rose-400">(OUTBREAK)</span>}
                </td>
                <td className="py-2.5 text-white font-medium">{p.forecast_daily_consumption}</td>
                <td className="py-2.5 text-slate-400">{p.uncertainty_range[0]} – {p.uncertainty_range[1]}</td>
                <td className="py-2.5 text-rose-300 font-semibold">{p.days_until_stockout}d</td>
                <td className="py-2.5"><StatusBadge status={p.risk_category} /></td>
                <td className="py-2.5 text-xs text-slate-400 max-w-xs">{p.reason}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};
