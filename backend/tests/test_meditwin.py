import os
import sys
import pytest
from fastapi.testclient import TestClient

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.main import app
from app.database import Base, engine, SessionLocal
from seed.seed_data import seed_database
from app.algorithms.routing import find_shortest_path
from app.algorithms.redistribution import generate_redistribution_plan
from app.algorithms.procurement import generate_procurement_recommendations


@pytest.fixture(scope="module")
def client():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    seed_database(db, force=False)
    db.close()
    with TestClient(app) as c:
        yield c


def test_health_and_db_init(client):
    r = client.get("/api/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_facility_api(client):
    r = client.get("/api/facilities")
    assert r.status_code == 200
    data = r.json()
    assert len(data) >= 10


def test_inventory_api(client):
    r = client.get("/api/inventory")
    assert r.status_code == 200
    data = r.json()
    assert len(data) > 0
    first_id = data[0]["id"]
    orig_stock = data[0]["current_stock"]
    upd = client.put(f"/api/inventory/{first_id}", json={"current_stock": orig_stock + 10})
    assert upd.status_code == 200
    assert upd.json()["current_stock"] == orig_stock + 10
    # Restore
    client.put(f"/api/inventory/{first_id}", json={"current_stock": orig_stock})


def test_stockout_prediction(client):
    r = client.get("/api/predictions")
    assert r.status_code == 200
    preds = r.json()
    assert len(preds) > 0
    assert "days_until_stockout" in preds[0]
    assert "risk_category" in preds[0]


def test_redistribution_and_donor_surplus(client):
    r = client.post("/api/redistribution/generate")
    assert r.status_code == 200
    data = r.json()
    assert "proposals" in data
    assert data["count"] >= 0


def test_expiry_validation(client):
    r = client.get("/api/expiry?days=60")
    assert r.status_code == 200
    batches = r.json()
    assert isinstance(batches, list)


def test_blocked_and_alternative_route():
    db = SessionLocal()
    try:
        # Route 1 connects facility 1 and 2 directly
        res_open = find_shortest_path(db, 1, 2, blocked_route_ids=set())
        assert res_open["feasible"] is True

        res_blocked = find_shortest_path(db, 1, 2, blocked_route_ids={1})
        assert res_blocked["feasible"] is True
        assert res_blocked["is_alternative"] is True
        assert len(res_blocked["path_ids"]) > 2
    finally:
        db.close()


def test_simulation_run_and_get(client):
    r = client.post(
        "/api/simulation/run",
        json={
            "name": "Test Disruption",
            "scenario_type": "DISRUPTED",
            "duration_days": 30,
            "demand_increase_pct": 75.0,
            "supplier_delay_days": 9,
            "blocked_route_ids": [1],
        },
    )
    assert r.status_code == 200
    data = r.json()
    assert data["duration_days"] == 30
    assert "scenario_id" in data
    scen_id = data["scenario_id"]

    r2 = client.get(f"/api/simulation/{scen_id}")
    assert r2.status_code == 200
    assert r2.json()["scenario_id"] == scen_id


def test_procurement_calculation(client):
    r = client.get("/api/procurement")
    assert r.status_code == 200
    data = r.json()
    assert "recommendations" in data
    assert "active_orders" in data


def test_scenario_comparison(client):
    r = client.post(
        "/api/scenarios/compare",
        json={
            "duration_days": 30,
            "demand_increase_pct": 75.0,
            "supplier_delay_days": 9,
            "blocked_route_ids": [1],
        },
    )
    assert r.status_code == 200
    scenarios = r.json()["scenarios"]
    assert len(scenarios) == 5
    types = [s["scenario_type"] for s in scenarios]
    assert "BASELINE" in types
    assert "DISRUPTED" in types
    assert "COMBINED_RECOVERY" in types
