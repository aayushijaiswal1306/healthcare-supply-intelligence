from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.models import (
    SimulationScenario,
    SimulationResult,
    RedistributionProposal,
    Facility,
    Medicine,
    MedicineBatch,
    Inventory,
)
from app.schemas.schemas import SimulationRunRequest, ScenarioCompareRequest
from app.engine.digital_twin import run_digital_twin_simulation
from app.algorithms.redistribution import generate_redistribution_plan

router = APIRouter(prefix="/api", tags=["Digital Twin & Redistribution"])


@router.post("/simulation/run")
def run_simulation(payload: SimulationRunRequest, db: Session = Depends(get_db)):
    return run_digital_twin_simulation(
        db=db,
        name=payload.name,
        scenario_type=payload.scenario_type,
        duration_days=payload.duration_days,
        demand_increase_pct=payload.demand_increase_pct,
        supplier_delay_days=payload.supplier_delay_days,
        blocked_route_ids=payload.blocked_route_ids,
        outbreak_medicine_ids=payload.outbreak_medicine_ids,
        outbreak_multiplier=payload.outbreak_multiplier,
        save_result=True,
    )


@router.get("/simulation/{scenario_id}")
def get_simulation(scenario_id: int, db: Session = Depends(get_db)):
    scen = db.query(SimulationScenario).filter(SimulationScenario.id == scenario_id).first()
    res = db.query(SimulationResult).filter(SimulationResult.scenario_id == scenario_id).first()
    if not scen or not res:
        raise HTTPException(status_code=404, detail="Simulation scenario not found")
    return {
        "scenario_id": scen.id,
        "name": scen.name,
        "scenario_type": scen.scenario_type,
        "duration_days": scen.duration_days,
        "stockout_events": res.stockout_events,
        "total_unmet_demand": res.total_unmet_demand,
        "hospitals_at_risk": res.hospitals_at_risk,
        "expired_quantity": res.expired_quantity,
        "procurement_required_qty": res.procurement_required_qty,
        "inventory_utilisation_pct": res.inventory_utilisation_pct,
        "recovery_time_days": res.recovery_time_days,
        "daily_timeline": res.daily_timeline,
        "facility_summary": res.facility_summary,
        "explanation": res.explanation,
    }


@router.post("/simulation/reset")
def reset_simulations(db: Session = Depends(get_db)):
    db.query(SimulationResult).delete()
    db.query(SimulationScenario).delete()
    db.commit()
    return {"status": "reset", "message": "Simulation history cleared."}


@router.post("/scenarios/compare")
def compare_scenarios(payload: ScenarioCompareRequest, db: Session = Depends(get_db)):
    """
    Run all 5 scenarios from the exact same initial database snapshot:
    1. Baseline
    2. Disrupted
    3. Redistribution Recovery
    4. Procurement Recovery
    5. Combined Recovery
    """
    baseline = run_digital_twin_simulation(
        db, "Baseline", "BASELINE", payload.duration_days, 0.0, 0, [], [], 1.0, save_result=False
    )
    disrupted = run_digital_twin_simulation(
        db,
        "Disrupted",
        "DISRUPTED",
        payload.duration_days,
        payload.demand_increase_pct,
        payload.supplier_delay_days,
        payload.blocked_route_ids,
        payload.outbreak_medicine_ids,
        payload.outbreak_multiplier,
        save_result=False,
    )
    redist_rec = run_digital_twin_simulation(
        db,
        "Redistribution Recovery",
        "REDISTRIBUTION_RECOVERY",
        payload.duration_days,
        payload.demand_increase_pct,
        payload.supplier_delay_days,
        payload.blocked_route_ids,
        payload.outbreak_medicine_ids,
        payload.outbreak_multiplier,
        save_result=False,
    )
    proc_rec = run_digital_twin_simulation(
        db,
        "Procurement Recovery",
        "PROCUREMENT_RECOVERY",
        payload.duration_days,
        payload.demand_increase_pct,
        payload.supplier_delay_days,
        payload.blocked_route_ids,
        payload.outbreak_medicine_ids,
        payload.outbreak_multiplier,
        save_result=False,
    )
    combined = run_digital_twin_simulation(
        db,
        "Combined Recovery",
        "COMBINED_RECOVERY",
        payload.duration_days,
        payload.demand_increase_pct,
        payload.supplier_delay_days,
        payload.blocked_route_ids,
        payload.outbreak_medicine_ids,
        payload.outbreak_multiplier,
        save_result=False,
    )
    return {
        "scenarios": [baseline, disrupted, redist_rec, proc_rec, combined],
    }


# --- REDISTRIBUTION ---
@router.get("/redistribution")
def list_redistribution(db: Session = Depends(get_db)):
    props = db.query(RedistributionProposal).order_by(RedistributionProposal.id.desc()).all()
    facs = {f.id: f for f in db.query(Facility).all()}
    meds = {m.id: m for m in db.query(Medicine).all()}
    batches = {b.id: b for b in db.query(MedicineBatch).all()}
    return [
        {
            "id": p.id,
            "donor_facility_id": p.donor_facility_id,
            "donor_facility_name": facs[p.donor_facility_id].name if p.donor_facility_id in facs else "",
            "recipient_facility_id": p.recipient_facility_id,
            "recipient_facility_name": facs[p.recipient_facility_id].name if p.recipient_facility_id in facs else "",
            "medicine_id": p.medicine_id,
            "medicine_name": meds[p.medicine_id].name if p.medicine_id in meds else "",
            "criticality": meds[p.medicine_id].criticality if p.medicine_id in meds else "MEDIUM",
            "batch_number": batches[p.batch_id].batch_number if p.batch_id in batches else "N/A",
            "quantity": p.quantity,
            "route_path": p.route_path,
            "travel_time_days": p.travel_time_days,
            "estimated_departure": p.estimated_departure.isoformat(),
            "estimated_arrival": p.estimated_arrival.isoformat(),
            "status": p.status,
            "reason": p.reason,
            "expected_risk_reduction": p.expected_risk_reduction,
        }
        for p in props
    ]


@router.post("/redistribution/generate")
def generate_redistribution(
    demand_multiplier: float = 1.0,
    blocked_route_ids: Optional[List[int]] = None,
    db: Session = Depends(get_db),
):
    props = generate_redistribution_plan(
        db,
        planning_horizon_days=14,
        blocked_route_ids=set(blocked_route_ids or []),
        demand_multiplier=demand_multiplier,
        save_to_db=True,
    )
    return {"proposals": props, "count": len(props)}


@router.post("/redistribution/{proposal_id}/approve")
def approve_redistribution(proposal_id: int, db: Session = Depends(get_db)):
    prop = db.query(RedistributionProposal).filter(RedistributionProposal.id == proposal_id).first()
    if not prop:
        raise HTTPException(status_code=404, detail="Redistribution proposal not found")
    if prop.status == "APPROVED":
        return {"status": "already_approved", "id": prop.id}

    # Update inventory records persistently
    donor_inv = (
        db.query(Inventory)
        .filter(Inventory.facility_id == prop.donor_facility_id, Inventory.medicine_id == prop.medicine_id)
        .first()
    )
    rec_inv = (
        db.query(Inventory)
        .filter(Inventory.facility_id == prop.recipient_facility_id, Inventory.medicine_id == prop.medicine_id)
        .first()
    )
    if donor_inv and donor_inv.current_stock >= prop.quantity:
        donor_inv.current_stock -= prop.quantity
    if rec_inv:
        rec_inv.current_stock += prop.quantity

    prop.status = "APPROVED"
    db.commit()
    return {"status": "approved", "id": prop.id, "message": "Transfer approved and inventory updated."}
