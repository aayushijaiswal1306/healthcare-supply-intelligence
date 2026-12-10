import React, { useEffect, useState } from "react";
import { fetchProcurement, fetchSupplierReliability } from "../services/api";
import { StatusBadge } from "../components/StatusBadge";

export const ProcurementPage: React.FC = () => {
  const [data, setData] = useState<any>({ active_orders: [], recommendations: [] });
  const [suppliers, setSuppliers] = useState<any[]>([]);

  useEffect(() => {
    fetchProcurement().then(setData);
    fetchSupplierReliability().then(setSuppliers);
  }, []);

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-white">Intelligent Procurement & Supplier Reliability</h2>
        <p className="text-sm text-slate-400">Dynamic reorder points accounting for in-transit orders, redistribution, and supplier lead times.</p>
      </div>

      <div className="bg-[#0b1224] border border-slate-800/80 rounded-xl p-5">
        <h3 className="text-base font-semibold text-white mb-3">Supplier Reliability Scorecard</h3>
        <div className="overflow-x-auto">
          <table className="w-full text-sm text-left">
            <thead className="text-xs text-slate-400 border-b border-slate-800">
              <tr>
                <th className="pb-2">Supplier</th>
                <th className="pb-2">Region</th>
                <th className="pb-2">Avg Lead Time</th>
                <th className="pb-2">Delay Freq</th>
                <th className="pb-2">Fulfilment</th>
                <th className="pb-2">Reliability Score</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/60">
              {suppliers.map((s) => (
                <tr key={s.id}>
                  <td className="py-2.5 font-medium text-white">{s.name}</td>
                  <td className="py-2.5 text-slate-300">{s.region}</td>
                  <td className="py-2.5 text-slate-300">{s.avg_lead_time_days}d</td>
                  <td className="py-2.5 text-amber-300">{s.delay_frequency_pct}%</td>
                  <td className="py-2.5 text-emerald-300">{s.fulfilment_rate_pct}%</td>
                  <td className="py-2.5 font-bold text-cyan-400">{s.reliability_score}%</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      <div className="bg-[#0b1224] border border-slate-800/80 rounded-xl p-5">
        <h3 className="text-base font-semibold text-white mb-3">Recommended Purchase Orders ({data.recommendations.length})</h3>
        <div className="overflow-x-auto">
          <table className="w-full text-sm text-left">
            <thead className="text-xs text-slate-400 border-b border-slate-800">
              <tr>
                <th className="pb-2">Facility</th>
                <th className="pb-2">Medicine</th>
                <th className="pb-2">Suggested Qty</th>
                <th className="pb-2">Supplier</th>
                <th className="pb-2">Est. Cost</th>
                <th className="pb-2">Est. Delivery</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/60">
              {data.recommendations.slice(0, 20).map((r: any, idx: number) => (
                <tr key={idx}>
                  <td className="py-2.5 text-slate-200">{r.facility_name}</td>
                  <td className="py-2.5 text-slate-300">{r.medicine_name}</td>
                  <td className="py-2.5 font-semibold text-cyan-300">{r.suggested_order_qty}</td>
                  <td className="py-2.5 text-slate-300">{r.supplier_name}</td>
                  <td className="py-2.5 text-white">${r.estimated_cost.toLocaleString()}</td>
                  <td className="py-2.5 text-slate-400">{r.estimated_delivery_date}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      <div className="bg-[#0b1224] border border-slate-800/80 rounded-xl p-5">
        <h3 className="text-base font-semibold text-white mb-3">Active In-Transit Purchase Orders</h3>
        <div className="overflow-x-auto">
          <table className="w-full text-sm text-left">
            <thead className="text-xs text-slate-400 border-b border-slate-800">
              <tr>
                <th className="pb-2">Order #</th>
                <th className="pb-2">Facility</th>
                <th className="pb-2">Medicine</th>
                <th className="pb-2">Qty</th>
                <th className="pb-2">ETA</th>
                <th className="pb-2">Status</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/60">
              {data.active_orders.map((o: any) => (
                <tr key={o.id}>
                  <td className="py-2.5 font-mono text-xs text-cyan-300">{o.order_number}</td>
                  <td className="py-2.5 text-slate-200">{o.facility_name}</td>
                  <td className="py-2.5 text-slate-300">{o.medicine_name}</td>
                  <td className="py-2.5 text-white">{o.quantity}</td>
                  <td className="py-2.5 text-slate-300">{o.expected_delivery_date}</td>
                  <td className="py-2.5"><StatusBadge status={o.status} /></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};
