# Healthcare Supply Intelligence – MediTwin

**Predict Shortages. Optimise Distribution. Protect Healthcare Access.**

> **Note:** This is a hackathon prototype using simulated healthcare supply-chain data.

## Overview

MediTwin is an AI-powered Healthcare Supply Chain Digital Twin platform that predicts essential medicine shortages before they happen and recommends intelligent redistribution, procurement, and recovery strategies across a multi-hospital network.

## Key Features

- **Overview Dashboard**: Real-time KPIs, 14-day consumption trends, facility days-of-cover, highest-risk stockout predictions, and cold-chain alerts.
- **Healthcare Supply Chain Digital Twin**: Day-by-day simulation engine supporting demand surges (e.g. +75%), supplier delays (e.g. +9 days), blocked transportation routes, and outbreak multipliers. Compares **Baseline vs Disrupted vs Redistribution vs Procurement vs Combined Recovery**.
- **Predictive Stockout Intelligence**: Moving-average and trend-adjusted statistical forecasting with uncertainty ranges and outbreak simulation.
- **Predictive Multi-Hospital Redistribution**: Greedy criticality-aware, FEFO-compliant allocation preserving donor safety stock.
- **Medicine Expiry Rescue Network**: Identifies batches approaching expiry and recommends FEFO rescue transfers.
- **Intelligent Procurement & Supplier Reliability**: Dynamic reorder points accounting for in-transit orders, redistribution, and supplier lead times/reliability.
- **Geospatial & Cold-Chain Network Intelligence**: Interactive Leaflet map of facilities and routes, NetworkX Dijkstra shortest-path & alternative route finder, and cold-chain temperature excursion alerts.
- **Explainable AI Decision Assistant**: Data-grounded explanations generated directly from backend calculations.

## Technology Stack

- **Frontend**: React, TypeScript, Vite, Tailwind CSS, Recharts, Lucide React, React Router, Axios, Leaflet
- **Backend**: Python, FastAPI, Pydantic, SQLAlchemy, Uvicorn
- **Database**: SQLite (`meditwin.db`, auto-initialized and seeded on first startup)
- **Data & Intelligence**: Pandas, NumPy, Scikit-learn, NetworkX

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

## Example Demonstration Sequence (Digital Twin)

1. Open **Digital Twin** in the sidebar.
2. Set **Duration** to `30` days, **Demand Surge** to `75%`, **Supplier Delay** to `9` days, and select a **Blocked Route**.
3. Click **Run Disrupted Simulation** to observe day-by-day stockouts and unmet demand.
4. Click **Generate Recovery Plan** to compute FEFO, safety-stock-preserving redistribution transfers.
5. Click **Compare Baseline vs Disrupted vs Recovered** to evaluate all 5 scenarios side-by-side.
