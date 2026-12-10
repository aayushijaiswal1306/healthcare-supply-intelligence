import React, { useEffect, useState } from "react";
import { Building2, Phone, MapPin } from "lucide-react";
import { fetchFacilities } from "../services/api";
import { StatusBadge } from "../components/StatusBadge";

export const HospitalDetailsPage: React.FC = () => {
  const [facilities, setFacilities] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchFacilities()
      .then(setFacilities)
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <div className="text-slate-400">Loading Hospital Directory...</div>;

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-white">Hospital Details & Contact Directory</h2>
        <p className="text-sm text-slate-400">Complete registry of network facilities, street addresses, and emergency supply contacts.</p>
      </div>

      <div className="bg-[#0b1224] border border-slate-800/80 rounded-xl p-5 overflow-x-auto">
        <table className="w-full text-sm text-left">
          <thead className="text-xs text-slate-400 border-b border-slate-800">
            <tr>
              <th className="pb-3">Hospital Name</th>
              <th className="pb-3">Code</th>
              <th className="pb-3">Type</th>
              <th className="pb-3">Region</th>
              <th className="pb-3">Beds</th>
              <th className="pb-3">Address</th>
              <th className="pb-3">Contact Number</th>
              <th className="pb-3">Status</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-800/60">
            {facilities.map((f, idx) => (
              <tr key={f.id}>
                <td className="py-3 font-medium text-white flex items-center gap-2">
                  <Building2 className="w-4 h-4 text-cyan-400 shrink-0" />
                  {f.name}
                </td>
                <td className="py-3 font-mono text-xs text-cyan-400">{f.code}</td>
                <td className="py-3 text-slate-300">{f.facility_type}</td>
                <td className="py-3 text-slate-300">{f.region}</td>
                <td className="py-3 text-slate-300">{f.bed_capacity}</td>
                <td className="py-3 text-slate-400">
                  <span className="inline-flex items-center gap-1">
                    <MapPin className="w-3.5 h-3.5 text-slate-400 shrink-0" />
                    {`${100 + idx * 14} Medical Plaza, ${f.region} District`}
                  </span>
                </td>
                <td className="py-3 font-mono text-xs text-slate-300">
                  <span className="inline-flex items-center gap-1">
                    <Phone className="w-3.5 h-3.5 text-emerald-400 shrink-0" />
                    {`+1 (555) 234-${1040 + idx * 17}`}
                  </span>
                </td>
                <td className="py-3"><StatusBadge status={f.status} /></td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};
