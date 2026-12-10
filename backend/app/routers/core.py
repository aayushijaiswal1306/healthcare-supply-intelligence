from datetime import date, timedelta
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.models import (
    Facility,
    Medicine,
    Inventory,
    MedicineBatch,
    Supplier,
    PurchaseOrder,
    TransportationRoute,
    StorageCondition,
    HistoricalConsumption,
    RedistributionProposal,
)
from app.schemas.schemas import (
    FacilityCreate,
    InventoryUpdate,
    PredictionRunRequest,
    RouteOptimiseRequest,
)
from app.algorithms.forecasting import compute_predictions
from app.algorithms.procurement import generate_procurement_recommendations
from app.algorithms.routing import find_shortest_path
from seed.seed_data import seed_database

router = APIRouter(prefix="/api", tags=["Core Supply Chain"])


@router.get("/health")
def health_check():
    return {"status": "ok", "service": "MediTwin Healthcare Supply Intelligence API"}


@router.post("/demo/reset")
def reset_demo_data(db: Session = Depends(get_db)):
    seed_database(db, force=True)
    return {"status": "reset_complete", "message": "Demo database re-initialized with fresh simulated data."}


# --- FACILITIES ---
@router.get("/facilities")
def list_facilities(db: Session = Depends(get_db)):
    facilities = db.query(Facility).all()
    invs = db.query(Inventory).all()
    fac_invs = {}
    for inv in invs:
        fac_invs.setdefault(inv.facility_id, []).append(inv)

    out = []
    for f in facilities:
        f_list = fac_invs.get(f.id, [])
        min_cover = min((i.current_stock / max(1.0, i.avg_daily_consumption) for i in f_list), default=20.0)
        avg_cover = sum((i.current_stock / max(1.0, i.avg_daily_consumption) for i in f_list)) / max(1, len(f_list))
        if min_cover <= 5.0:
            status = "CRITICAL"
        elif min_cover <= 10.0:
            status = "LOW"
        elif avg_cover >= 25.0:
            status = "SURPLUS"
        else:
            status = "HEALTHY"
        out.append(
            {
                "id": f.id,
                "name": f.name,
                "code": f.code,
                "facility_type": f.facility_type,
                "region": f.region,
                "latitude": f.latitude,
                "longitude": f.longitude,
                "bed_capacity": f.bed_capacity,
                "is_cold_chain_capable": f.is_cold_chain_capable,
                "status": status,
                "avg_days_cover": round(avg_cover, 1),
            }
        )
    return out


@router.get("/facilities/{facility_id}")
def get_facility(facility_id: int, db: Session = Depends(get_db)):
    f = db.query(Facility).filter(Facility.id == facility_id).first()
    if not f:
        raise HTTPException(status_code=404, detail="Facility not found")
    return f


@router.post("/facilities", status_code=201)
def create_facility(payload: FacilityCreate, db: Session = Depends(get_db)):
    existing = db.query(Facility).filter((Facility.name == payload.name) | (Facility.code == payload.code)).first()
    if existing:
        raise HTTPException(status_code=400, detail="Facility with this name or code already exists")
    f = Facility(**payload.model_dump())
    db.add(f)
    db.commit()
    db.refresh(f)
    return f


# --- MEDICINES ---
@router.get("/medicines")
def list_medicines(db: Session = Depends(get_db)):
    return db.query(Medicine).all()


@router.get("/medicines/{medicine_id}")
def get_medicine(medicine_id: int, db: Session = Depends(get_db)):
    m = db.query(Medicine).filter(Medicine.id == medicine_id).first()
    if not m:
        raise HTTPException(status_code=404, detail="Medicine not found")
    return m


# --- INVENTORY ---
def _format_inventory(inv: Inventory, fac: Facility, med: Medicine) -> dict:
    days_cover = round(inv.current_stock / max(1.0, inv.avg_daily_consumption), 1)
    if days_cover <= 5.0:
        status = "CRITICAL"
    elif days_cover <= 10.0:
        status = "LOW"
    elif days_cover >= 26.0:
        status = "SURPLUS"
    else:
        status = "HEALTHY"
    return {
        "id": inv.id,
        "facility_id": fac.id,
        "facility_name": fac.name,
        "medicine_id": med.id,
        "medicine_name": med.name,
        "criticality": med.criticality,
        "unit": med.unit,
        "current_stock": round(inv.current_stock, 1),
        "safety_stock": round(inv.safety_stock, 1),
        "reorder_point": round(inv.reorder_point, 1),
        "max_capacity": round(inv.max_capacity, 1),
        "avg_daily_consumption": round(inv.avg_daily_consumption, 1),
        "days_of_cover": days_cover,
        "status": status,
    }


@router.get("/inventory")
def list_inventory(db: Session = Depends(get_db)):
    invs = db.query(Inventory).all()
    facs = {f.id: f for f in db.query(Facility).all()}
    meds = {m.id: m for m in db.query(Medicine).all()}
    return [_format_inventory(i, facs[i.facility_id], meds[i.medicine_id]) for i in invs if i.facility_id in facs and i.medicine_id in meds]


@router.get("/inventory/{facility_id}")
def get_facility_inventory(facility_id: int, db: Session = Depends(get_db)):
    fac = db.query(Facility).filter(Facility.id == facility_id).first()
    if not fac:
        raise HTTPException(status_code=404, detail="Facility not found")
    invs = db.query(Inventory).filter(Inventory.facility_id == facility_id).all()
    meds = {m.id: m for m in db.query(Medicine).all()}
    return [_format_inventory(i, fac, meds[i.medicine_id]) for i in invs if i.medicine_id in meds]


@router.put("/inventory/{inventory_id}")
def update_inventory(inventory_id: int, payload: InventoryUpdate, db: Session = Depends(get_db)):
    inv = db.query(Inventory).filter(Inventory.id == inventory_id).first()
    if not inv:
        raise HTTPException(status_code=404, detail="Inventory record not found")
    if payload.current_stock is not None:
        inv.current_stock = payload.current_stock
    if payload.safety_stock is not None:
        inv.safety_stock = payload.safety_stock
    if payload.reorder_point is not None:
        inv.reorder_point = payload.reorder_point
    db.commit()
    db.refresh(inv)
    fac = db.query(Facility).filter(Facility.id == inv.facility_id).first()
    med = db.query(Medicine).filter(Medicine.id == inv.medicine_id).first()
    return _format_inventory(inv, fac, med)


# --- PREDICTIONS ---
@router.get("/predictions")
def get_predictions(db: Session = Depends(get_db)):
    return compute_predictions(db)


@router.post("/predictions/run")
def run_predictions(payload: PredictionRunRequest, db: Session = Depends(get_db)):
    return compute_predictions(
        db,
        outbreak_medicine_ids=payload.outbreak_medicine_ids,
        outbreak_multiplier=payload.outbreak_multiplier,
        horizon_days=payload.horizon_days,
    )


# --- EXPIRY RESCUE ---
@router.get("/expiry")
def get_expiry_batches(days: int = 60, db: Session = Depends(get_db)):
    today = date.today()
    cutoff = today + timedelta(days=days)
    batches = (
        db.query(MedicineBatch)
        .filter(MedicineBatch.quantity > 0, MedicineBatch.expiry_date <= cutoff)
        .order_by(MedicineBatch.expiry_date.asc())
        .all()
    )
    facs = {f.id: f for f in db.query(Facility).all()}
    meds = {m.id: m for m in db.query(Medicine).all()}
    out = []
    for b in batches:
        days_left = (b.expiry_date - today).days
        med = meds.get(b.medicine_id)
        fac = facs.get(b.facility_id)
        if not med or not fac:
            continue
        out.append(
            {
                "id": b.id,
                "batch_number": b.batch_number,
                "facility_id": fac.id,
                "facility_name": fac.name,
                "medicine_id": med.id,
                "medicine_name": med.name,
                "quantity": b.quantity,
                "expiry_date": b.expiry_date.isoformat(),
                "days_until_expiry": days_left,
                "potential_wastage_value": round(b.quantity * med.unit_cost, 2),
                "status": "EXPIRED" if days_left <= 0 else ("CRITICAL" if days_left <= 25 else "WARNING"),
            }
        )
    return out


@router.post("/expiry/recommendations")
def generate_expiry_recommendations(db: Session = Depends(get_db)):
    from app.algorithms.redistribution import generate_redistribution_plan
    props = generate_redistribution_plan(db, save_to_db=False)
    return {"recommendations": props, "count": len(props)}


# --- PROCUREMENT & SUPPLIERS ---
@router.get("/procurement")
def get_procurement(db: Session = Depends(get_db)):
    pos = db.query(PurchaseOrder).all()
    facs = {f.id: f for f in db.query(Facility).all()}
    meds = {m.id: m for m in db.query(Medicine).all()}
    sups = {s.id: s for s in db.query(Supplier).all()}
    active_pos = [
        {
            "id": p.id,
            "order_number": p.order_number,
            "facility_name": facs[p.facility_id].name if p.facility_id in facs else "",
            "medicine_name": meds[p.medicine_id].name if p.medicine_id in meds else "",
            "supplier_name": sups[p.supplier_id].name if p.supplier_id in sups else "",
            "quantity": p.quantity,
            "expected_delivery_date": p.expected_delivery_date.isoformat(),
            "status": p.status,
        }
        for p in pos
    ]
    recs = generate_procurement_recommendations(db)
    return {"active_orders": active_pos, "recommendations": recs}


@router.post("/procurement/generate")
def generate_procurement(supplier_delay_days: int = 0, demand_multiplier: float = 1.0, db: Session = Depends(get_db)):
    recs = generate_procurement_recommendations(db, supplier_delay_days=supplier_delay_days, demand_multiplier=demand_multiplier)
    return {"recommendations": recs, "count": len(recs)}


@router.get("/suppliers")
def list_suppliers(db: Session = Depends(get_db)):
    return db.query(Supplier).all()


@router.get("/suppliers/reliability")
def supplier_reliability(db: Session = Depends(get_db)):
    suppliers = db.query(Supplier).order_by(Supplier.reliability_score.desc()).all()
    return [
        {
            "id": s.id,
            "name": s.name,
            "region": s.region,
            "avg_lead_time_days": s.avg_lead_time_days,
            "delay_frequency_pct": round(s.delay_frequency * 100, 1),
            "fulfilment_rate_pct": round(s.fulfilment_rate * 100, 1),
            "reliability_score": s.reliability_score,
            "on_time_orders": s.on_time_orders,
            "total_orders": s.total_orders,
        }
        for s in suppliers
    ]


# --- ROUTES ---
@router.get("/routes")
def list_routes(db: Session = Depends(get_db)):
    routes = db.query(TransportationRoute).all()
    facs = {f.id: f for f in db.query(Facility).all()}
    return [
        {
            "id": r.id,
            "source_facility_id": r.source_facility_id,
            "source_name": facs[r.source_facility_id].name if r.source_facility_id in facs else "",
            "target_facility_id": r.target_facility_id,
            "target_name": facs[r.target_facility_id].name if r.target_facility_id in facs else "",
            "distance_km": r.distance_km,
            "travel_time_days": r.travel_time_days,
            "is_blocked": r.is_blocked,
            "road_condition": r.road_condition,
            "cold_chain_supported": r.cold_chain_supported,
        }
        for r in routes
    ]


@router.post("/routes/optimise")
def optimise_route(payload: RouteOptimiseRequest, db: Session = Depends(get_db)):
    return find_shortest_path(db, payload.source_facility_id, payload.target_facility_id, set(payload.blocked_route_ids))


# --- STORAGE & COLD CHAIN ---
@router.get("/storage/alerts")
def storage_alerts(db: Session = Depends(get_db)):
    readings = db.query(StorageCondition).all()
    facs = {f.id: f for f in db.query(Facility).all()}
    return [
        {
            "id": s.id,
            "facility_id": s.facility_id,
            "facility_name": facs[s.facility_id].name if s.facility_id in facs else "",
            "unit_name": s.unit_name,
            "required_range_c": f"{s.required_min_c}°C – {s.required_max_c}°C",
            "current_temp_c": s.current_temp_c,
            "status": s.status,
            "recorded_at": s.recorded_at.isoformat(),
            "action_required": "Review cold-chain batches for potential excursion" if s.status != "NORMAL" else "Normal",
        }
        for s in readings
    ]


# --- INSIGHTS & DASHBOARD SUMMARY ---
@router.get("/insights")
def get_insights(db: Session = Depends(get_db)):
    facilities = db.query(Facility).all()
    medicines = db.query(Medicine).all()
    inventories = db.query(Inventory).all()
    predictions = compute_predictions(db)
    expiry_items = get_expiry_batches(45, db)
    pending_redists = db.query(RedistributionProposal).filter(RedistributionProposal.status == "PENDING").count()
    proc_recs = generate_procurement_recommendations(db)
    storage = storage_alerts(db)

    total_stock = round(sum(i.current_stock for i in inventories), 0)
    critical_hospitals = len({p["facility_id"] for p in predictions if p["risk_category"] in ("CRITICAL", "HIGH")})
    health_score = round(max(10.0, 100.0 - (critical_hospitals * 6.5) - (len(expiry_items) * 0.8)), 1)

    # Historical consumption last 14 days aggregated
    today = date.today()
    cutoff = today - timedelta(days=14)
    hist_rows = db.query(HistoricalConsumption).filter(HistoricalConsumption.record_date >= cutoff).all()
    daily_agg = {}
    for r in hist_rows:
        d_str = r.record_date.isoformat()
        daily_agg[d_str] = daily_agg.get(d_str, 0.0) + r.quantity_consumed
    consumption_trend = [{"date": k, "quantity": round(v, 0)} for k, v in sorted(daily_agg.items())]

    return {
        "kpis": {
            "total_facilities": len(facilities),
            "medicines_monitored": len(medicines),
            "total_inventory_units": total_stock,
            "hospitals_at_risk": critical_hospitals,
            "expiring_batches_count": len(expiry_items),
            "pending_transfers": pending_redists,
            "procurement_recommendations": len(proc_recs),
            "network_health_score": health_score,
        },
        "highest_risk_predictions": predictions[:6],
        "consumption_trend": consumption_trend,
        "storage_alerts": [s for s in storage if s["status"] != "NORMAL"],
        "explanations": [
            f"Network Health Score is {health_score}%: {critical_hospitals} facilities have CRITICAL or HIGH stockout risk.",
            f"{len(expiry_items)} medicine batches are approaching expiry within 45 days and require FEFO redistribution.",
            f"{len(proc_recs)} procurement orders are recommended after accounting for in-transit deliveries.",
        ],
    }
