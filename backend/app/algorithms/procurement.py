from datetime import date, timedelta
from typing import List, Dict, Any
from sqlalchemy.orm import Session
from app.models.models import (
    Inventory,
    Facility,
    Medicine,
    Supplier,
    PurchaseOrder,
    RedistributionProposal,
)


def generate_procurement_recommendations(
    db: Session,
    supplier_delay_days: int = 0,
    demand_multiplier: float = 1.0,
    planning_horizon_days: int = 21,
) -> List[Dict[str, Any]]:
    """
    Calculate procurement requirements after accounting for incoming POs and pending/approved redistributions.
    Selects the most reliable supplier and adjusts lead time for delays.
    """
    today = date.today()
    facilities = {f.id: f for f in db.query(Facility).all()}
    medicines = {m.id: m for m in db.query(Medicine).all()}
    suppliers = db.query(Supplier).order_by(Supplier.reliability_score.desc()).all()
    best_supplier = suppliers[0] if suppliers else None

    inventories = db.query(Inventory).all()
    incoming_pos = db.query(PurchaseOrder).filter(PurchaseOrder.status == "IN_TRANSIT").all()
    incoming_map: Dict[tuple, float] = {}
    for po in incoming_pos:
        key = (po.facility_id, po.medicine_id)
        incoming_map[key] = incoming_map.get(key, 0.0) + po.quantity

    redists = db.query(RedistributionProposal).filter(RedistributionProposal.status.in_(["PENDING", "APPROVED"])).all()
    redist_in_map: Dict[tuple, float] = {}
    for r in redists:
        key = (r.recipient_facility_id, r.medicine_id)
        redist_in_map[key] = redist_in_map.get(key, 0.0) + r.quantity

    recommendations: List[Dict[str, Any]] = []
    for inv in inventories:
        fac = facilities.get(inv.facility_id)
        med = medicines.get(inv.medicine_id)
        if not fac or not med or not best_supplier:
            continue

        daily_demand = max(1.0, inv.avg_daily_consumption * demand_multiplier)
        incoming_qty = incoming_map.get((fac.id, med.id), 0.0)
        redist_qty = redist_in_map.get((fac.id, med.id), 0.0)
        effective_stock = inv.current_stock + incoming_qty + redist_qty

        effective_lead_time = best_supplier.avg_lead_time_days + supplier_delay_days
        dynamic_reorder_point = daily_demand * effective_lead_time + inv.safety_stock
        target_stock = daily_demand * planning_horizon_days + inv.safety_stock

        if effective_stock < dynamic_reorder_point:
            suggested_qty = round(max(0.0, target_stock - effective_stock), 0)
            if suggested_qty < 10.0:
                continue

            rec_order_date = today
            est_delivery = today + timedelta(days=int(round(effective_lead_time)))
            est_cost = round(suggested_qty * med.unit_cost, 2)

            reason = (
                f"Effective stock ({effective_stock:.0f} {med.unit}, including {incoming_qty:.0f} incoming PO & "
                f"{redist_qty:.0f} redistribution) is below dynamic reorder point ({dynamic_reorder_point:.0f}). "
                f"Selected {best_supplier.name} (reliability {best_supplier.reliability_score:.0f}%, "
                f"lead time {effective_lead_time:.1f}d)."
            )

            recommendations.append(
                {
                    "facility_id": fac.id,
                    "facility_name": fac.name,
                    "medicine_id": med.id,
                    "medicine_name": med.name,
                    "criticality": med.criticality,
                    "current_stock": round(inv.current_stock, 1),
                    "forecast_daily_demand": round(daily_demand, 1),
                    "safety_stock": round(inv.safety_stock, 1),
                    "reorder_point": round(dynamic_reorder_point, 1),
                    "incoming_orders_qty": round(incoming_qty, 1),
                    "redistribution_covered_qty": round(redist_qty, 1),
                    "supplier_id": best_supplier.id,
                    "supplier_name": best_supplier.name,
                    "supplier_reliability": best_supplier.reliability_score,
                    "effective_lead_time_days": round(effective_lead_time, 1),
                    "suggested_order_qty": suggested_qty,
                    "estimated_cost": est_cost,
                    "recommended_order_date": rec_order_date.isoformat(),
                    "estimated_delivery_date": est_delivery.isoformat(),
                    "reason": reason,
                }
            )

    recommendations.sort(key=lambda x: x["suggested_order_qty"], reverse=True)
    return recommendations
