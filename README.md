# Healthcare Supply Intelligence – MediTwin

**Predict Shortages. Optimise Distribution. Protect Healthcare Access.**

> **Note:** This is a hackathon prototype using simulated healthcare supply-chain data.

---

## Problem Statement

Healthcare facilities frequently face sudden essential medicine shortages, uneven stock distribution, expired inventory wastage, and supply chain disruptions (demand surges, supplier delays, blocked transport routes). Traditional inventory systems are reactive rather than predictive.

## Proposed Solution

**MediTwin** is an AI-powered **Healthcare Supply Chain Digital Twin** that creates a live virtual representation of a multi-hospital supply network. Administrators can monitor inventory, predict stockouts, simulate disruptions day by day, identify transferable surplus, optimise FEFO redistribution, and compare recovery strategies in real time.

---

## System Architecture

```text
+-------------------------------------------------------------------+
|                     React + TypeScript Frontend                   |
|  (Vite • Tailwind CSS • Recharts • Leaflet • Axios • Router)      |
|                                                                   |
|  Overview | Digital Twin | Inventory | Predictions | Redistribution|
|  Expiry Rescue | Procurement | Network Intel | AI Insights | Hosp |
+---------------------------------+---------------------------------+
                                  | REST API (HTTP / JSON)
                                  v
+-------------------------------------------------------------------+
|                      FastAPI Backend Server                       |
|                  (Python • Pydantic • Uvicorn)                    |
|                                                                   |
|  +-----------------------+  +----------------------------------+  |
|  | Digital Twin Engine   |  | Intelligence & Optimisation      |  |
|  | (Day-by-Day Simulator)|  | - Moving Avg & Trend Forecasting |  |
|  | - Baseline            |  | - FEFO Redistribution            |  |
|  | - Disrupted           |  | - Criticality-Aware Allocation   |  |
|  | - Recovery Scenarios  |  | - Procurement & Supplier Scoring |  |
|  +-----------------------+  | - NetworkX Dijkstra Routing      |  |
|                             +----------------------------------+  |
+---------------------------------+---------------------------------+
                                  | SQLAlchemy ORM
                                  v
+-------------------------------------------------------------------+
|                     SQLite Database (meditwin.db)                 |
|  Facilities | Medicines | Inventory | Batches | Consumption       |
|  Suppliers | PurchaseOrders | Routes | Redistribution | Scenarios |
+-------------------------------------------------------------------+
```

---

## Key Features

- **Overview Dashboard**: Real-time KPIs, 14-day consumption trends, facility days-of-cover, highest-risk stockout predictions, Ops Snapshot, and cold-chain alerts.
- **Healthcare Supply Chain Digital Twin**: Day-by-day simulation engine supporting demand surges (e.g. +75%), supplier delays (e.g. +9 days), blocked transportation routes, and outbreak multipliers. Compares **Baseline vs Disrupted vs Redistribution vs Procurement vs Combined Recovery**.
- **Predictive Stockout Intelligence**: Moving-average and trend-adjusted statistical forecasting with uncertainty ranges and outbreak simulation.
- **Predictive Multi-Hospital Redistribution**: Greedy criticality-aware, FEFO-compliant allocation preserving donor safety stock.
- **Medicine Expiry Rescue Network**: Identifies batches approaching expiry and recommends FEFO rescue transfers.
- **Intelligent Procurement & Supplier Reliability**: Dynamic reorder points accounting for in-transit orders, redistribution, and supplier lead times/reliability.
- **Geospatial & Cold-Chain Network Intelligence**: Interactive Leaflet map (OpenStreetMap, no API keys required), NetworkX Dijkstra shortest-path & alternative route finder, and cold-chain temperature excursion alerts.
- **Explainable AI Decision Assistant**: Data-grounded explanations generated directly from backend calculations.
- **Hospital Details**: Complete directory of network facilities with addresses and contact information.

---

## Database Schema Overview

The SQLite database (`meditwin.db`) is auto-initialized and seeded on first startup with 11 hospitals, 18 essential medicines, 180 days of historical consumption, batches, suppliers, purchase orders, routes, and cold-chain readings:

- `facilities` — Hospital metadata, coordinates, bed capacity, cold-chain capability.
- `medicines` — Essential medicines, criticality weights, cold-chain temperature ranges.
- `inventory` — Current stock, safety stock, reorder points, max capacity, average daily consumption.
- `medicine_batches` — Batch-level quantities, manufacture dates, expiry dates, quarantine flags.
- `historical_consumption` — 6 months of daily consumption records per facility and medicine.
- `suppliers` & `purchase_orders` — Supplier reliability metrics and incoming deliveries.
- `transportation_routes` — Weighted network edges with distance, travel time, and blockage status.
- `redistribution_proposals` — Generated and approved inter-hospital transfers.
- `simulation_scenarios` & `simulation_results` — Stored Digital Twin runs and metrics.
- `storage_conditions` — Cold-chain temperature monitoring readings.

---

## Methodology

- **Digital Twin Simulation**: Runs on an in-memory snapshot of the database so original inventory is never mutated. Processes each day sequentially: incoming deliveries, batch expiry, demand deduction (never negative; unmet demand recorded separately), and transfer arrivals.
- **Forecasting**: Uses 14-day vs 30-day moving averages with linear trend adjustment and historical standard deviation for uncertainty bounds.
- **Redistribution**: Computes `Safe Surplus = Current Stock - Forecast Horizon Demand - Safety Stock`. Matches surplus donors to high-priority recipients using FEFO batches and Dijkstra shortest paths.
- **Routing**: Uses NetworkX Dijkstra's algorithm weighted by `travel_time_days`, automatically excluding blocked edges and reporting when no route is available.

---

## Technology Stack

- **Frontend**: React, TypeScript, Vite, Tailwind CSS, Recharts, Lucide React, React Router, Axios, Leaflet
- **Backend**: Python, FastAPI, Pydantic, SQLAlchemy, Uvicorn
- **Database**: SQLite (`meditwin.db`)
- **Data & Intelligence**: Pandas, NumPy, Scikit-learn, NetworkX

---

## Local Setup & Running the Application

### 1. Backend

```bash
cd backend
python -m venv venv
# Windows PowerShell:
.\venv\Scripts\Activate.ps1
# macOS/Linux:
# source venv/bin/activate

pip install -r requirements.txt
uvicorn app.main:app --reload
```

The FastAPI backend will start at `http://localhost:8000` with Swagger UI available at `http://localhost:8000/docs`.

### 2. Frontend

```bash
cd frontend
npm install
npm run dev
```

The React frontend will start at `http://localhost:5173`.

### 3. Running Backend Tests

```bash
.\backend\venv\Scripts\pytest backend\tests\test_meditwin.py -v
```

---

## Example Demonstration Sequence (Digital Twin)

1. Open **Digital Twin** in the sidebar.
2. Set **Duration** to `30` days, **Demand Surge** to `75%`, **Supplier Delay** to `9` days, and select a **Blocked Route**.
3. Click **Run Disrupted Simulation** to observe day-by-day stockouts and unmet demand.
4. Click **Generate Recovery Plan** to compute FEFO, safety-stock-preserving redistribution transfers.
5. Click **Compare Baseline vs Disrupted vs Recovered** to evaluate all 5 scenarios side-by-side.
