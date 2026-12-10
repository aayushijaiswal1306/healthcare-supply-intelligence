import React, { useEffect, useState } from "react";
import { RefreshCw, CheckCircle2 } from "lucide-react";
import { fetchRedistribution, generateRedistribution, approveRedistribution } from "../services/api";
import { StatusBadge } from "../components/StatusBadge";

export const RedistributionPage: React.FC = () => {
  const [proposals, setProposals] = useState<any[]>([]);
  const [loading, setLoading] = useState(false);

  const load = () => fetchRedistribution().then(setProposals);
  useEffect(() => {
    load();
  }, []);

  const handleGenerate = async () => {
    setLoading(true);
    try {
      await generateRedistribution(1.0, []);
      await load();
    } finally {
      setLoading(false);
    }
  };

  const handleApprove = async (id: number) => {
    await approveRedistribution(id);
    load();
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-2xl font-bold text-white">Multi-Hospital Redistribution</h2>
          <p className="text-sm text-slate-400">FEFO & criticality-aware transfers preserving donor safety stock.</p>
        </div>
        <button
          onClick={handleGenerate}
          disabled={loading}
          className="flex items-center gap-2 px-4 py-2 rounded-lg bg-cyan-600 hover:bg-cyan-500 text-sm font-semibold text-white cursor-pointer"
        >
          <RefreshCw className="w-4 h-4" /> Generate Plan
        </button>
      </div>

      <div className="bg-[#0b1224] border border-slate-800/80 rounded-xl p-5 overflow-x-auto">
        <table className="w-full text-sm text-left">
          <thead className="text-xs text-slate-400 border-b border-slate-800">
            <tr>
              <th className="pb-2">Donor</th>
              <th className="pb-2">Recipient</th>
              <th className="pb-2">Medicine</th>
              <th className="pb-2">Qty</th>
              <th className="pb-2">ETA</th>
              <th className="pb-2">Status</th>
              <th className="pb-2">Action</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-800/60">
            {proposals.map((p) => (
              <tr key={p.id}>
                <td className="py-2.5 text-cyan-300">{p.donor_facility_name}</td>
                <td className="py-2.5 text-rose-300">{p.recipient_facility_name}</td>
                <td className="py-2.5 text-slate-200">{p.medicine_name}</td>
                <td className="py-2.5 font-semibold text-white">{p.quantity}</td>
                <td className="py-2.5 text-slate-300">{p.estimated_arrival} ({p.travel_time_days}d)</td>
                <td className="py-2.5"><StatusBadge status={p.status} /></td>
                <td className="py-2.5">
                  {p.status === "PENDING" && (
                    <button
                      onClick={() => handleApprove(p.id)}
                      className="flex items-center gap-1 text-xs text-emerald-400 hover:text-emerald-300 cursor-pointer"
                    >
                      <CheckCircle2 className="w-4 h-4" /> Approve
                    </button>
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};
