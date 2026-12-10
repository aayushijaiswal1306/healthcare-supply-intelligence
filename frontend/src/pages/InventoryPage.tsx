import React, { useEffect, useState } from "react";
import { Search, Edit3 } from "lucide-react";
import { fetchInventory, updateInventory } from "../services/api";
import { StatusBadge } from "../components/StatusBadge";

export const InventoryPage: React.FC = () => {
  const [items, setItems] = useState<any[]>([]);
  const [search, setSearch] = useState("");
  const [statusFilter, setStatusFilter] = useState("ALL");
  const [editing, setEditing] = useState<any>(null);
  const [newStock, setNewStock] = useState(0);

  const load = () => fetchInventory().then(setItems);
  useEffect(() => {
    load();
  }, []);

  const filtered = items.filter((i) => {
    const matchSearch =
      i.facility_name.toLowerCase().includes(search.toLowerCase()) ||
      i.medicine_name.toLowerCase().includes(search.toLowerCase());
    const matchStatus = statusFilter === "ALL" || i.status === statusFilter;
    return matchSearch && matchStatus;
  });

  const handleSave = async () => {
    if (!editing) return;
    await updateInventory(editing.id, { current_stock: newStock });
    setEditing(null);
    load();
  };

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-white">Hospital Inventory</h2>
        <p className="text-sm text-slate-400">Real-time stock levels, safety thresholds, and persistent updates.</p>
      </div>

      <div className="flex flex-wrap gap-3">
        <div className="relative flex-1 min-w-[220px]">
          <Search className="w-4 h-4 text-slate-400 absolute left-3 top-3" />
          <input
            type="text"
            placeholder="Search facility or medicine..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="w-full bg-[#0b1224] border border-slate-800 rounded-lg pl-9 pr-4 py-2 text-sm text-white"
          />
        </div>
        <select
          value={statusFilter}
          onChange={(e) => setStatusFilter(e.target.value)}
          className="bg-[#0b1224] border border-slate-800 rounded-lg px-3 py-2 text-sm text-white"
        >
          <option value="ALL">All Statuses</option>
          <option value="CRITICAL">Critical</option>
          <option value="LOW">Low</option>
          <option value="HEALTHY">Healthy</option>
          <option value="SURPLUS">Surplus</option>
        </select>
      </div>

      <div className="bg-[#0b1224] border border-slate-800/80 rounded-xl p-5 overflow-x-auto">
        <table className="w-full text-sm text-left">
          <thead className="text-xs text-slate-400 border-b border-slate-800">
            <tr>
              <th className="pb-2">Facility</th>
              <th className="pb-2">Medicine</th>
              <th className="pb-2">Criticality</th>
              <th className="pb-2">Stock</th>
              <th className="pb-2">Safety Stock</th>
              <th className="pb-2">Days Cover</th>
              <th className="pb-2">Status</th>
              <th className="pb-2">Action</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-800/60">
            {filtered.slice(0, 60).map((i) => (
              <tr key={i.id}>
                <td className="py-2.5 text-slate-200">{i.facility_name}</td>
                <td className="py-2.5 text-slate-300">{i.medicine_name}</td>
                <td className="py-2.5"><StatusBadge status={i.criticality} /></td>
                <td className="py-2.5 font-medium text-white">{i.current_stock}</td>
                <td className="py-2.5 text-slate-400">{i.safety_stock}</td>
                <td className="py-2.5 text-cyan-300">{i.days_of_cover}d</td>
                <td className="py-2.5"><StatusBadge status={i.status} /></td>
                <td className="py-2.5">
                  <button
                    onClick={() => {
                      setEditing(i);
                      setNewStock(i.current_stock);
                    }}
                    className="text-cyan-400 hover:text-cyan-300 flex items-center gap-1 text-xs cursor-pointer"
                  >
                    <Edit3 className="w-3.5 h-3.5" /> Edit
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {editing && (
        <div className="fixed inset-0 bg-black/60 flex items-center justify-center z-50">
          <div className="bg-[#0b1224] border border-slate-700 rounded-xl p-6 w-full max-w-md space-y-4">
            <h3 className="text-lg font-semibold text-white">Update Inventory</h3>
            <p className="text-xs text-slate-400">{editing.facility_name} — {editing.medicine_name}</p>
            <div>
              <label className="block text-xs text-slate-400 mb-1">Current Stock ({editing.unit})</label>
              <input
                type="number"
                value={newStock}
                onChange={(e) => setNewStock(Number(e.target.value))}
                className="w-full bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-sm text-white"
              />
            </div>
            <div className="flex justify-end gap-2">
              <button onClick={() => setEditing(null)} className="px-4 py-2 rounded-lg bg-slate-800 text-xs text-slate-300 cursor-pointer">
                Cancel
              </button>
              <button onClick={handleSave} className="px-4 py-2 rounded-lg bg-cyan-600 text-xs font-semibold text-white cursor-pointer">
                Save Changes
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
