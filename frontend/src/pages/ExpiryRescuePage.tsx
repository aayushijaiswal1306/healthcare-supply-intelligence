import React, { useEffect, useState } from "react";
import { fetchExpiryBatches, generateExpiryRecommendations } from "../services/api";
import { StatusBadge } from "../components/StatusBadge";

export const ExpiryRescuePage: React.FC = () => {
  const [batches, setBatches] = useState<any[]>([]);
  const [recs, setRecs] = useState<any[]>([]);

  useEffect(() => {
    fetchExpiryBatches(60).then(setBatches);
  }, []);

  const handleRescue = async () => {
    const res = await generateExpiryRecommendations();
    setRecs(res.recommendations || []);
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-2xl font-bold text-white">Medicine Expiry Rescue Network (FEFO)</h2>
          <p className="text-sm text-slate-400">Identify batches approaching expiry and rescue them before wastage.</p>
        </div>
        <button onClick={handleRescue} className="px-4 py-2 rounded-lg bg-amber-600 hover:bg-amber-500 text-sm font-semibold text-white cursor-pointer">
          Generate Rescue Transfers
        </button>
      </div>

      <div className="bg-[#0b1224] border border-slate-800/80 rounded-xl p-5 overflow-x-auto">
        <table className="w-full text-sm text-left">
          <thead className="text-xs text-slate-400 border-b border-slate-800">
            <tr>
              <th className="pb-2">Batch</th>
              <th className="pb-2">Facility</th>
              <th className="pb-2">Medicine</th>
              <th className="pb-2">Qty</th>
              <th className="pb-2">Expiry Date</th>
              <th className="pb-2">Days Left</th>
              <th className="pb-2">At-Risk Value</th>
              <th className="pb-2">Status</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-800/60">
            {batches.map((b) => (
              <tr key={b.id}>
                <td className="py-2.5 font-mono text-xs text-cyan-300">{b.batch_number}</td>
                <td className="py-2.5 text-slate-200">{b.facility_name}</td>
                <td className="py-2.5 text-slate-300">{b.medicine_name}</td>
                <td className="py-2.5 text-white font-medium">{b.quantity}</td>
                <td className="py-2.5 text-slate-300">{b.expiry_date}</td>
                <td className="py-2.5 text-amber-300 font-semibold">{b.days_until_expiry}d</td>
                <td className="py-2.5 text-slate-300">${b.potential_wastage_value.toLocaleString()}</td>
                <td className="py-2.5"><StatusBadge status={b.status} /></td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {recs.length > 0 && (
        <div className="bg-[#0b1224] border border-slate-800/80 rounded-xl p-5">
          <h3 className="text-base font-semibold text-white mb-3">FEFO Rescue Recommendations ({recs.length})</h3>
          <div className="space-y-2">
            {recs.slice(0, 8).map((r, i) => (
              <div key={i} className="p-3 rounded-lg bg-slate-900 border border-slate-800 text-xs text-slate-300">
                <span className="text-cyan-300 font-semibold">{r.donor_facility_name}</span> →{" "}
                <span className="text-rose-300 font-semibold">{r.recipient_facility_name}</span>: {r.quantity} units of{" "}
                <span className="text-white font-medium">{r.medicine_name}</span> ({r.reason})
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};
