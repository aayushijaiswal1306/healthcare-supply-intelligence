import React, { useEffect, useRef, useState } from "react";
import L from "leaflet";
import { fetchFacilities, fetchRoutes, fetchStorageAlerts, optimiseRoute } from "../services/api";
import { StatusBadge } from "../components/StatusBadge";

export const NetworkIntelligencePage: React.FC = () => {
  const mapRef = useRef<HTMLDivElement>(null);
  const mapInstance = useRef<L.Map | null>(null);

  const [facilities, setFacilities] = useState<any[]>([]);
  const [routes, setRoutes] = useState<any[]>([]);
  const [storage, setStorage] = useState<any[]>([]);
  const [sourceId, setSourceId] = useState<number>(1);
  const [targetId, setTargetId] = useState<number>(2);
  const [blockedId, setBlockedId] = useState<number | "">("");
  const [routeResult, setRouteResult] = useState<any>(null);

  useEffect(() => {
    Promise.all([fetchFacilities(), fetchRoutes(), fetchStorageAlerts()]).then(([facs, rts, sto]) => {
      setFacilities(facs);
      setRoutes(rts);
      setStorage(sto);
      if (facs.length >= 2) {
        setSourceId(facs[0].id);
        setTargetId(facs[1].id);
      }

      if (mapRef.current && !mapInstance.current) {
        const map = L.map(mapRef.current).setView([28.6139, 77.209], 11);
        L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
          attribution: "&copy; OpenStreetMap contributors",
        }).addTo(map);

        const facMap: Record<number, any> = {};
        facs.forEach((f: any) => {
          facMap[f.id] = f;
          const color =
            f.status === "CRITICAL" ? "#f43f5e" : f.status === "LOW" ? "#fb923c" : f.status === "SURPLUS" ? "#06b6d4" : "#10b981";
          L.circleMarker([f.latitude, f.longitude], {
            radius: 8,
            fillColor: color,
            color: "#0f172a",
            weight: 2,
            fillOpacity: 0.9,
          })
            .bindPopup(`<b>${f.name}</b><br/>Type: ${f.facility_type}<br/>Status: ${f.status}`)
            .addTo(map);
        });

        rts.forEach((r: any) => {
          const s = facMap[r.source_facility_id];
          const t = facMap[r.target_facility_id];
          if (s && t) {
            L.polyline(
              [
                [s.latitude, s.longitude],
                [t.latitude, t.longitude],
              ],
              { color: r.is_blocked ? "#f43f5e" : "#38bdf8", weight: 2, opacity: 0.5 }
            ).addTo(map);
          }
        });

        mapInstance.current = map;
      }
    });
  }, []);

  const handleOptimise = async () => {
    const res = await optimiseRoute({
      source_facility_id: sourceId,
      target_facility_id: targetId,
      blocked_route_ids: blockedId ? [Number(blockedId)] : [],
    });
    setRouteResult(res);
  };

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-white">Geospatial & Cold-Chain Network Intelligence</h2>
        <p className="text-sm text-slate-400">Interactive hospital network map, Dijkstra shortest-path routing, and cold-chain monitoring.</p>
      </div>

      <div className="bg-[#0b1224] border border-slate-800/80 rounded-xl p-4">
        <div ref={mapRef} className="h-80 w-full rounded-lg z-0" />
      </div>

      <div className="bg-[#0b1224] border border-slate-800/80 rounded-xl p-5 space-y-4">
        <h3 className="text-base font-semibold text-white">Dijkstra Shortest-Path & Alternative Route Finder</h3>
        <div className="flex flex-wrap gap-3 items-end">
          <div>
            <label className="block text-xs text-slate-400 mb-1">Source Facility</label>
            <select value={sourceId} onChange={(e) => setSourceId(Number(e.target.value))} className="bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-sm text-white">
              {facilities.map((f) => (
                <option key={f.id} value={f.id}>{f.name}</option>
              ))}
            </select>
          </div>
          <div>
            <label className="block text-xs text-slate-400 mb-1">Target Facility</label>
            <select value={targetId} onChange={(e) => setTargetId(Number(e.target.value))} className="bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-sm text-white">
              {facilities.map((f) => (
                <option key={f.id} value={f.id}>{f.name}</option>
              ))}
            </select>
          </div>
          <div>
            <label className="block text-xs text-slate-400 mb-1">Simulate Blocked Route</label>
            <select value={blockedId} onChange={(e) => setBlockedId(e.target.value ? Number(e.target.value) : "")} className="bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-sm text-white">
              <option value="">None</option>
              {routes.map((r) => (
                <option key={r.id} value={r.id}>{r.source_name.split(" ")[0]} ↔ {r.target_name.split(" ")[0]}</option>
              ))}
            </select>
          </div>
          <button onClick={handleOptimise} className="px-4 py-2 rounded-lg bg-cyan-600 hover:bg-cyan-500 text-sm font-semibold text-white cursor-pointer">
            Find Optimal Route
          </button>
        </div>

        {routeResult && (
          <div className="p-3 rounded-lg bg-slate-900 border border-slate-800 text-sm">
            {routeResult.feasible ? (
              <div className="space-y-1">
                <p className="text-emerald-400 font-semibold">{routeResult.reason}</p>
                <p className="text-slate-200">Path: {routeResult.path_names.join(" → ")}</p>
                <p className="text-xs text-slate-400">Travel Time: {routeResult.total_travel_days} days | Distance: {routeResult.total_distance_km} km</p>
              </div>
            ) : (
              <p className="text-rose-400 font-semibold">{routeResult.reason}</p>
            )}
          </div>
        )}
      </div>

      <div className="bg-[#0b1224] border border-slate-800/80 rounded-xl p-5">
        <h3 className="text-base font-semibold text-white mb-3">Cold-Chain Storage Monitoring</h3>
        <div className="overflow-x-auto">
          <table className="w-full text-sm text-left">
            <thead className="text-xs text-slate-400 border-b border-slate-800">
              <tr>
                <th className="pb-2">Facility</th>
                <th className="pb-2">Unit</th>
                <th className="pb-2">Required Range</th>
                <th className="pb-2">Current Temp</th>
                <th className="pb-2">Status</th>
                <th className="pb-2">Action</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/60">
              {storage.map((s) => (
                <tr key={s.id}>
                  <td className="py-2.5 text-slate-200">{s.facility_name}</td>
                  <td className="py-2.5 text-slate-300">{s.unit_name}</td>
                  <td className="py-2.5 text-slate-400">{s.required_range_c}</td>
                  <td className="py-2.5 font-semibold text-white">{s.current_temp_c}°C</td>
                  <td className="py-2.5"><StatusBadge status={s.status} /></td>
                  <td className="py-2.5 text-xs text-slate-400">{s.action_required}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};
