import axios from "axios";

const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL ||
  (import.meta.env.PROD ? "/api" : "http://localhost:8000/api");

export const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    "Content-Type": "application/json",
  },
});

export const fetchInsights = () => api.get("/insights").then((r) => r.data);
export const fetchFacilities = () => api.get("/facilities").then((r) => r.data);
export const fetchMedicines = () => api.get("/medicines").then((r) => r.data);
export const fetchInventory = () => api.get("/inventory").then((r) => r.data);
export const updateInventory = (id: number, data: { current_stock?: number; safety_stock?: number; reorder_point?: number }) =>
  api.put(`/inventory/${id}`, data).then((r) => r.data);

export const fetchPredictions = () => api.get("/predictions").then((r) => r.data);
export const runPredictions = (data: { outbreak_medicine_ids?: number[]; outbreak_multiplier?: number; horizon_days?: number }) =>
  api.post("/predictions/run", data).then((r) => r.data);

export const runSimulation = (data: any) => api.post("/simulation/run", data).then((r) => r.data);
export const compareScenarios = (data: any) => api.post("/scenarios/compare", data).then((r) => r.data);
export const resetSimulation = () => api.post("/simulation/reset").then((r) => r.data);

export const fetchRedistribution = () => api.get("/redistribution").then((r) => r.data);
export const generateRedistribution = (demand_multiplier = 1.0, blocked_route_ids: number[] = []) =>
  api.post(`/redistribution/generate?demand_multiplier=${demand_multiplier}`, blocked_route_ids).then((r) => r.data);
export const approveRedistribution = (id: number) => api.post(`/redistribution/${id}/approve`).then((r) => r.data);

export const fetchExpiryBatches = (days = 60) => api.get(`/expiry?days=${days}`).then((r) => r.data);
export const generateExpiryRecommendations = () => api.post("/expiry/recommendations").then((r) => r.data);

export const fetchProcurement = () => api.get("/procurement").then((r) => r.data);
export const generateProcurement = (supplier_delay_days = 0, demand_multiplier = 1.0) =>
  api.post(`/procurement/generate?supplier_delay_days=${supplier_delay_days}&demand_multiplier=${demand_multiplier}`).then((r) => r.data);

export const fetchSupplierReliability = () => api.get("/suppliers/reliability").then((r) => r.data);
export const fetchRoutes = () => api.get("/routes").then((r) => r.data);
export const optimiseRoute = (data: { source_facility_id: number; target_facility_id: number; blocked_route_ids: number[] }) =>
  api.post("/routes/optimise", data).then((r) => r.data);

export const fetchStorageAlerts = () => api.get("/storage/alerts").then((r) => r.data);
export const resetDemoData = () => api.post("/demo/reset").then((r) => r.data);
