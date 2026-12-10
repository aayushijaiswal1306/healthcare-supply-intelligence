import React from "react";

const COLORS: Record<string, string> = {
  CRITICAL: "bg-rose-500/20 text-rose-300 border-rose-500/40",
  HIGH: "bg-amber-500/20 text-amber-300 border-amber-500/40",
  WARNING: "bg-amber-500/20 text-amber-300 border-amber-500/40",
  LOW: "bg-orange-500/20 text-orange-300 border-orange-500/40",
  MEDIUM: "bg-sky-500/20 text-sky-300 border-sky-500/40",
  HEALTHY: "bg-emerald-500/20 text-emerald-300 border-emerald-500/40",
  NORMAL: "bg-emerald-500/20 text-emerald-300 border-emerald-500/40",
  SURPLUS: "bg-cyan-500/20 text-cyan-300 border-cyan-500/40",
  APPROVED: "bg-emerald-500/20 text-emerald-300 border-emerald-500/40",
  PENDING: "bg-amber-500/20 text-amber-300 border-amber-500/40",
  IN_TRANSIT: "bg-cyan-500/20 text-cyan-300 border-cyan-500/40",
};

export const StatusBadge: React.FC<{ status: string }> = ({ status }) => {
  const cls = COLORS[status?.toUpperCase()] || "bg-slate-700/50 text-slate-300 border-slate-600";
  return (
    <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium border ${cls}`}>
      {status}
    </span>
  );
};
