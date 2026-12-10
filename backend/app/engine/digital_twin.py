from datetime import date, timedelta
from typing import Dict, Any, List, Optional, Set
from sqlalchemy.orm import Session
from app.models.models import (
    Facility,
    Medicine,
    Inventory,
    MedicineBatch,
    PurchaseOrder,
    SimulationScenario,
    SimulationResult,
)
from app.algorithms.redistribution import generate_redistribution_plan
from app.algorithms.procurement import generate_procurement_recommendations


def run_digital_twin_simulation(
    db: Session,
    name: str,
    scenario_type: str = "DISRUPTED",
    duration_days: int = 30,
    demand_increase_pct: float = 0.0,
    supplier_delay_days: int = 0,
    blocked_route_ids: Optional[List[int]] = None,
    outbreak_medicine_ids: Optional[List[int]] = None,
    outbreak_multiplier: float = 1.0,
    save_result: bool = True,
) -> Dict[str, Any]:
    """
    Day-by-day Digital Twin simulation engine.
    Always starts from a clean in-memory snapshot of the database so original inventory is never mutated.
    """
    today = date.today()
    blocked_set: Set[int] = set(blocked_route_ids or [])
    outbreak_set: Set[int] = set(outbreak_medicine_ids or [])
    demand_mult = 1.0 + (demand_increase_pct / 100.0)

    facilities = {f.id: f for f in db.query(Facility).all()}
    medicines = {m.id: m for m in db.query(Medicine).all()}
    inventories = db.query(Inventory).all()
    batches = db.query(MedicineBatch).filter(MedicineBatch.quantity > 0).all()
    pos = db.query(PurchaseOrder).filter(PurchaseOrder.status == "IN_TRANSIT").all()

    # In-memory state snapshot
    stock_state: Dict[tuple, float] = {}
    safety_state: Dict[tuple, float] = {}
    daily_base_demand: Dict[tuple, float] = {}
    max_cap_state: Dict[tuple, float] = {}

    for inv in inventories:
        key = (inv.facility_id, inv.medicine_id)
        stock_state[key] = float(inv.current_stock)
        safety_state[key] = float(inv.safety_stock)
        daily_base_demand[key] = float(inv.avg_daily_consumption)
        max_cap_state[key] = float(inv.max_capacity)

    # Batch expiry schedule: (facility_id, medicine_id) -> list of [expiry_date, qty]
    batch_schedule: Dict[tuple, List[list]] = {}
    for b in batches:
        batch_schedule.setdefault((b.facility_id, b.medicine_id), []).append([b.expiry_date, float(b.quantity)])

    # Scheduled deliveries: day_offset -> list of (facility_id, medicine_id, qty)
    deliveries_by_day: Dict[int, List[tuple]] = {}
    for po in pos:
        base_eta = (po.expected_delivery_date - today).days
        actual_eta = max(1, base_eta + supplier_delay_days)
        if actual_eta <= duration_days:
            deliveries_by_day.setdefault(actual_eta, []).append((po.facility_id, po.medicine_id, float(po.quantity)))

    # Recovery actions if applicable
    scheduled_transfers: List[Dict[str, Any]] = []
    procurement_recs: List[Dict[str, Any]] = []

    if scenario_type in ("REDISTRIBUTION_RECOVERY", "COMBINED_RECOVERY"):
        scheduled_transfers = generate_redistribution_plan(
            db,
            planning_horizon_days=min(14, duration_days),
            blocked_route_ids=blocked_set,
            demand_multiplier=demand_mult,
            save_to_db=False,
        )
        for tr in scheduled_transfers:
            # Deduct from donor at departure (day 1) if donor has enough, arrive at day ceil(travel_time)
            dep_day = 1
            arr_day = max(2, int(round(tr["travel_time_days"])) + 1)
            d_key = (tr["donor_facility_id"], tr["medicine_id"])
            r_key = (tr["recipient_facility_id"], tr["medicine_id"])
            qty = float(tr["quantity"])
            if stock_state.get(d_key, 0.0) - qty >= safety_state.get(d_key, 0.0):
                stock_state[d_key] -= qty
                if arr_day <= duration_days:
                    deliveries_by_day.setdefault(arr_day, []).append((r_key[0], r_key[1], qty))

    if scenario_type in ("PROCUREMENT_RECOVERY", "COMBINED_RECOVERY"):
        procurement_recs = generate_procurement_recommendations(
            db,
            supplier_delay_days=supplier_delay_days,
            demand_multiplier=demand_mult,
            planning_horizon_days=duration_days,
        )
        for pr in procurement_recs:
            arr_day = max(2, int(round(pr["effective_lead_time_days"])))
            if arr_day <= duration_days:
                deliveries_by_day.setdefault(arr_day, []).append(
                    (pr["facility_id"], pr["medicine_id"], float(pr["suggested_order_qty"]))
                )

    # Simulation metrics
    total_unmet_demand = 0.0
    stockout_events = 0
    expired_quantity = 0.0
    first_stockout_day: Optional[int] = None
    last_stockout_day: Optional[int] = None
    hospitals_with_stockout: Set[int] = set()
    facility_unmet: Dict[int, float] = {fid: 0.0 for fid in facilities}
    daily_timeline: List[Dict[str, Any]] = []

    for day in range(1, duration_days + 1):
        sim_date = today + timedelta(days=day)
        day_unmet = 0.0
        day_stockouts = 0
        day_consumed = 0.0

        # 1. Process incoming deliveries & transfers arriving today
        for fid, mid, qty in deliveries_by_day.get(day, []):
            key = (fid, mid)
            stock_state[key] = stock_state.get(key, 0.0) + qty

        # 2. Check batch expiry
        for key, b_list in batch_schedule.items():
            for b_item in b_list:
                if b_item[1] > 0 and b_item[0] <= sim_date:
                    exp_qty = min(b_item[1], stock_state.get(key, 0.0))
                    if exp_qty > 0:
                        stock_state[key] -= exp_qty
                        expired_quantity += exp_qty
                    b_item[1] = 0.0

        # 3. Calculate demand & deduct consumption
        for key, current in list(stock_state.items()):
            fid, mid = key
            base_d = daily_base_demand.get(key, 10.0)
            eff_mult = demand_mult * (outbreak_multiplier if mid in outbreak_set else 1.0)
            demand = base_d * eff_mult

            if current >= demand:
                stock_state[key] = current - demand
                day_consumed += demand
            else:
                # Never allow negative inventory
                unmet = demand - current
                day_consumed += current
                stock_state[key] = 0.0
                day_unmet += unmet
                total_unmet_demand += unmet
                day_stockouts += 1
                stockout_events += 1
                hospitals_with_stockout.add(fid)
                facility_unmet[fid] = facility_unmet.get(fid, 0.0) + unmet
                if first_stockout_day is None:
                    first_stockout_day = day
                last_stockout_day = day

        total_stock_remaining = sum(stock_state.values())
        daily_timeline.append(
            {
                "day": day,
                "date": sim_date.isoformat(),
                "total_stock": round(total_stock_remaining, 1),
                "consumed": round(day_consumed, 1),
                "unmet_demand": round(day_unmet, 1),
                "stockout_events": day_stockouts,
            }
        )

    total_capacity = sum(max_cap_state.values()) or 1.0
    avg_stock = sum(d["total_stock"] for d in daily_timeline) / max(1, len(daily_timeline))
    inventory_utilisation_pct = round(min(100.0, (avg_stock / total_capacity) * 100.0), 1)
    procurement_required_qty = round(sum(p["suggested_order_qty"] for p in procurement_recs), 0)
    recovery_time_days = (last_stockout_day - first_stockout_day + 1) if first_stockout_day and last_stockout_day else 0

    facility_summary = []
    for fid, fac in facilities.items():
        fac_stock = sum(v for (f, _), v in stock_state.items() if f == fid)
        fac_unmet = round(facility_unmet.get(fid, 0.0), 1)
        facility_summary.append(
            {
                "facility_id": fid,
                "facility_name": fac.name,
                "ending_stock": round(fac_stock, 1),
                "unmet_demand": fac_unmet,
                "status": "CRITICAL" if fac_unmet > 0 else "HEALTHY",
            }
        )
    facility_summary.sort(key=lambda x: x["unmet_demand"], reverse=True)

    # Data-grounded explanation
    most_affected = [f["facility_name"] for f in facility_summary if f["unmet_demand"] > 0][:3]
    explanation_parts = [
        f"Simulated {duration_days} days under {scenario_type.replace('_', ' ')} "
        f"(+{demand_increase_pct:.0f}% demand, +{supplier_delay_days}d supplier delay, {len(blocked_set)} blocked routes)."
    ]
    if stockout_events > 0:
        explanation_parts.append(
            f"Recorded {stockout_events} stockout events across {len(hospitals_with_stockout)} hospitals "
            f"with {total_unmet_demand:,.0f} units of unmet demand. Most affected: {', '.join(most_affected)}."
        )
    else:
        explanation_parts.append("Zero stockout events occurred; all facility demands were met.")

    if scheduled_transfers:
        explanation_parts.append(f"Executed {len(scheduled_transfers)} redistribution transfers.")
    if procurement_recs:
        explanation_parts.append(f"Recommended {len(procurement_recs)} emergency procurement orders ({procurement_required_qty:,.0f} units).")

    explanation = " ".join(explanation_parts)

    result_payload = {
        "name": name,
        "scenario_type": scenario_type,
        "duration_days": duration_days,
        "stockout_events": stockout_events,
        "total_unmet_demand": round(total_unmet_demand, 1),
        "hospitals_at_risk": len(hospitals_with_stockout),
        "expired_quantity": round(expired_quantity, 1),
        "procurement_required_qty": procurement_required_qty,
        "inventory_utilisation_pct": inventory_utilisation_pct,
        "recovery_time_days": recovery_time_days,
        "daily_timeline": daily_timeline,
        "facility_summary": facility_summary,
        "explanation": explanation,
    }

    if save_result:
        scen = SimulationScenario(
            name=name,
            scenario_type=scenario_type,
            duration_days=duration_days,
            demand_increase_pct=demand_increase_pct,
            supplier_delay_days=supplier_delay_days,
            blocked_route_ids=list(blocked_set),
            outbreak_medicine_ids=list(outbreak_set),
            outbreak_multiplier=outbreak_multiplier,
        )
        db.add(scen)
        db.flush()

        res = SimulationResult(
            scenario_id=scen.id,
            stockout_events=stockout_events,
            total_unmet_demand=round(total_unmet_demand, 1),
            hospitals_at_risk=len(hospitals_with_stockout),
            expired_quantity=round(expired_quantity, 1),
            procurement_required_qty=procurement_required_qty,
            inventory_utilisation_pct=inventory_utilisation_pct,
            recovery_time_days=recovery_time_days,
            daily_timeline=daily_timeline,
            facility_summary=facility_summary,
            explanation=explanation,
        )
        db.add(res)
        db.commit()
        result_payload["scenario_id"] = scen.id

    return result_payload
