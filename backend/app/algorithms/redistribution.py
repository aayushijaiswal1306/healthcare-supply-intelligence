from datetime import date, timedelta
from typing import List, Dict, Any, Optional, Set
from sqlalchemy.orm import Session
from app.models.models import (
    Inventory,
    MedicineBatch,
    Facility,
    Medicine,
    RedistributionProposal,
    PurchaseOrder,
)
from app.algorithms.routing import find_shortest_path


def generate_redistribution_plan(
    db: Session,
    planning_horizon_days: int = 14,
    blocked_route_ids: Optional[Set[int]] = None,
    demand_multiplier: float = 1.0,
    save_to_db: bool = True,
) -> List[Dict[str, Any]]:
    """
    Greedy criticality-aware, FEFO-compliant, route-feasible redistribution algorithm.
    Preserves donor safety stock and rejects transfers that expire before arrival or arrive after stockout.
    """
    today = date.today()
    blocked = blocked_route_ids or set()

    facilities = {f.id: f for f in db.query(Facility).all()}
    medicines = {m.id: m for m in db.query(Medicine).all()}
    inventories = db.query(Inventory).all()
    batches = (
        db.query(MedicineBatch)
        .filter(MedicineBatch.quantity > 0, MedicineBatch.is_quarantined == False, MedicineBatch.expiry_date > today)
        .order_by(MedicineBatch.expiry_date.asc())  # FEFO
        .all()
    )

    # Group batches by (facility_id, medicine_id)
    batch_map: Dict[tuple, List[MedicineBatch]] = {}
    for b in batches:
        batch_map.setdefault((b.facility_id, b.medicine_id), []).append(b)

    # Incoming POs within planning horizon
    incoming_map: Dict[tuple, float] = {}
    pos = db.query(PurchaseOrder).filter(PurchaseOrder.status == "IN_TRANSIT").all()
    for po in pos:
        if po.expected_delivery_date <= today + timedelta(days=planning_horizon_days):
            key = (po.facility_id, po.medicine_id)
            incoming_map[key] = incoming_map.get(key, 0.0) + po.quantity

    # Group inventories by medicine
    inv_by_med: Dict[int, List[Inventory]] = {}
    for inv in inventories:
        inv_by_med.setdefault(inv.medicine_id, []).append(inv)

    proposals: List[Dict[str, Any]] = []

    if save_to_db:
        db.query(RedistributionProposal).filter(RedistributionProposal.status == "PENDING").delete()
        db.flush()

    for med_id, med_invs in inv_by_med.items():
        med = medicines.get(med_id)
        if not med:
            continue

        # Identify recipients (at risk) and donors (safe surplus)
        recipients = []
        donors = []

        for inv in med_invs:
            daily_demand = max(1.0, inv.avg_daily_consumption * demand_multiplier)
            horizon_demand = daily_demand * planning_horizon_days
            incoming = incoming_map.get((inv.facility_id, med_id), 0.0)
            projected_stock = inv.current_stock + incoming

            days_until_stockout = inv.current_stock / daily_demand
            target_stock = horizon_demand + inv.safety_stock

            if projected_stock < target_stock or days_until_stockout < 10.0:
                shortage_qty = max(0.0, target_stock - projected_stock)
                if shortage_qty > 5.0:
                    recipients.append(
                        {
                            "inv": inv,
                            "shortage_qty": shortage_qty,
                            "days_until_stockout": days_until_stockout,
                            "priority_score": med.criticality_weight * (15.0 / max(0.5, days_until_stockout)),
                        }
                    )
            else:
                safe_surplus = inv.current_stock - horizon_demand - inv.safety_stock
                if safe_surplus > 10.0:
                    donors.append(
                        {
                            "inv": inv,
                            "available_surplus": safe_surplus,
                        }
                    )

        # Sort recipients by criticality-aware priority (highest first)
        recipients.sort(key=lambda r: r["priority_score"], reverse=True)

        for rec in recipients:
            rec_inv = rec["inv"]
            rec_fac = facilities[rec_inv.facility_id]
            needed = rec["shortage_qty"]

            for don in donors:
                if needed <= 5.0:
                    break
                if don["available_surplus"] <= 10.0:
                    continue

                don_inv = don["inv"]
                don_fac = facilities[don_inv.facility_id]

                # Check route feasibility
                route = find_shortest_path(db, don_fac.id, rec_fac.id, blocked)
                if not route["feasible"]:
                    continue

                travel_days = route["total_travel_days"]
                est_departure = today
                est_arrival = today + timedelta(days=int(max(1, round(travel_days))))

                # Check if transfer arrives before predicted stockout (or helps mitigate)
                if travel_days > rec["days_until_stockout"] + 2.0:
                    continue

                # Pick FEFO batch that won't expire before arrival + 5 days buffer
                don_batches = batch_map.get((don_fac.id, med_id), [])
                valid_batch = None
                for b in don_batches:
                    if b.quantity > 0 and b.expiry_date > est_arrival + timedelta(days=5):
                        valid_batch = b
                        break

                if not valid_batch:
                    continue

                transfer_qty = round(min(needed, don["available_surplus"], valid_batch.quantity), 0)
                if transfer_qty < 5.0:
                    continue

                don["available_surplus"] -= transfer_qty
                needed -= transfer_qty
                risk_reduction = round(min(95.0, (transfer_qty / max(1.0, rec["shortage_qty"])) * 80.0), 1)

                reason = (
                    f"{rec_fac.name} faces {med.criticality} shortage in {rec['days_until_stockout']:.1f} days. "
                    f"{don_fac.name} holds {don['available_surplus'] + transfer_qty:.0f} {med.unit} safe surplus. "
                    f"FEFO batch {valid_batch.batch_number} (exp {valid_batch.expiry_date}) routed in {travel_days:.1f}d"
                    + (" via alternative path." if route["is_alternative"] else ".")
                )

                prop_dict = {
                    "donor_facility_id": don_fac.id,
                    "donor_facility_name": don_fac.name,
                    "recipient_facility_id": rec_fac.id,
                    "recipient_facility_name": rec_fac.name,
                    "medicine_id": med.id,
                    "medicine_name": med.name,
                    "criticality": med.criticality,
                    "batch_id": valid_batch.id,
                    "batch_number": valid_batch.batch_number,
                    "quantity": transfer_qty,
                    "route_path": route["path_names"],
                    "travel_time_days": travel_days,
                    "is_alternative_route": route["is_alternative"],
                    "estimated_departure": est_departure.isoformat(),
                    "estimated_arrival": est_arrival.isoformat(),
                    "status": "PENDING",
                    "reason": reason,
                    "expected_risk_reduction": risk_reduction,
                }

                if save_to_db:
                    db_prop = RedistributionProposal(
                        donor_facility_id=don_fac.id,
                        recipient_facility_id=rec_fac.id,
                        medicine_id=med.id,
                        batch_id=valid_batch.id,
                        quantity=transfer_qty,
                        route_path=route["path_names"],
                        travel_time_days=travel_days,
                        estimated_departure=est_departure,
                        estimated_arrival=est_arrival,
                        status="PENDING",
                        reason=reason,
                        expected_risk_reduction=risk_reduction,
                    )
                    db.add(db_prop)
                    db.flush()
                    prop_dict["id"] = db_prop.id

                proposals.append(prop_dict)

    if save_to_db:
        db.commit()

    return proposals
