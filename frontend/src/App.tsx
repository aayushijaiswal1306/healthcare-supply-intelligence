import React from "react";
import { BrowserRouter, Routes, Route } from "react-router-dom";
import { ControlTowerLayout } from "./layouts/ControlTowerLayout";
import { OverviewPage } from "./pages/OverviewPage";
import { DigitalTwinPage } from "./pages/DigitalTwinPage";
import { InventoryPage } from "./pages/InventoryPage";
import { PredictionsPage } from "./pages/PredictionsPage";
import { RedistributionPage } from "./pages/RedistributionPage";
import { ExpiryRescuePage } from "./pages/ExpiryRescuePage";
import { ProcurementPage } from "./pages/ProcurementPage";
import { NetworkIntelligencePage } from "./pages/NetworkIntelligencePage";
import { AIInsightsPage } from "./pages/AIInsightsPage";
import { HospitalDetailsPage } from "./pages/HospitalDetailsPage";

export function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<ControlTowerLayout />}>
          <Route index element={<OverviewPage />} />
          <Route path="digital-twin" element={<DigitalTwinPage />} />
          <Route path="inventory" element={<InventoryPage />} />
          <Route path="predictions" element={<PredictionsPage />} />
          <Route path="redistribution" element={<RedistributionPage />} />
          <Route path="expiry-rescue" element={<ExpiryRescuePage />} />
          <Route path="procurement" element={<ProcurementPage />} />
          <Route path="network" element={<NetworkIntelligencePage />} />
          <Route path="insights" element={<AIInsightsPage />} />
          <Route path="hospitals" element={<HospitalDetailsPage />} />
        </Route>
      </Routes>
    </BrowserRouter>
  );
}

export default App;
