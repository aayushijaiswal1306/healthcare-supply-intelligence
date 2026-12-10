from datetime import date, timedelta
from typing import List, Dict, Any, Optional
import numpy as np
from sqlalchemy.orm import Session
from app.models.models import Inventory, HistoricalConsumption, Facility, Medicine


def compute_predictions(
    db: Session,
    outbreak_medicine_ids: Optional[List[int]] = None,
    outbreak_multiplier: float = 1.0,
    horizon_days: int = 30,
) -> List[Dict[str, Any]]:
    """
    Calculate deterministic, statistical stockout predictions using moving averages,
    linear trend adjustment, and historical demand variability.
    """
    outbreak_set = set(outbreak_medicine_ids or [])
    today = date.today()

    inventories = db.query(Inventory).all()
    facilities = {f.id: f for f in db.query(Facility).all()}
    medicines = {m.id: m for m in db.query(Medicine).all()}

    # Load last 60 days of consumption in one query for efficiency
    cutoff = today - timedelta(days=60)
    rows = (
        db.query(HistoricalConsumption)
        .filter(HistoricalConsumption.record_date >= cutoff)
        .order_by(HistoricalConsumption.record_date.asc())
        .all()
    )
    history_map: Dict[tuple, List[float]] = {}
    for r in rows:
        history_map.setdefault((r.facility_id, r.medicine_id), []).append(r.quantity_consumed)

    results = []
    for inv in inventories:
        fac = facilities.get(inv.facility_id)
        med = medicines.get(inv.medicine_id)
        if not fac or not med:
            continue

        series = history_map.get((inv.facility_id, inv.medicine_id), [])
        if len(series) >= 14:
            arr = np.array(series, dtype=float)
            ma_14 = float(np.mean(arr[-14:]))
            ma_30 = float(np.mean(arr[-30:])) if len(arr) >= 30 else float(np.mean(arr))
            std_dev = float(np.std(arr[-30:])) if len(arr) >= 30 else float(np.std(arr))
            # Trend: compare recent 14-day MA to 30-day MA
            trend_delta = ma_14 - ma_30
            forecast_daily = max(1.0, ma_14 + 0.5 * trend_delta)
            if trend_delta > 0.05 * ma_30:
                trend_label = "INCREASING"
            elif trend_delta < -0.05 * ma_30:
                trend_label = "DECREASING"
            else:
                trend_label = "STABLE"
        else:
            forecast_daily = max(1.0, inv.avg_daily_consumption)
            std_dev = forecast_daily * 0.15
            trend_label = "STABLE"

        is_outbreak = med.id in outbreak_set and outbreak_multiplier > 1.0
        if is_outbreak:
            forecast_daily *= outbreak_multiplier

        lower_daily = round(max(0.5, forecast_daily - 1.28 * std_dev), 2)
        upper_daily = round(forecast_daily + 1.28 * std_dev, 2)
        forecast_daily_rounded = round(forecast_daily, 2)

        days_until_stockout = round(inv.current_stock / forecast_daily, 1) if forecast_daily > 0 else 999.0
        predicted_stockout_date = (today + timedelta(days=int(days_until_stockout))).isoformat()

        if days_until_stockout <= 5:
            risk_category = "CRITICAL"
        elif days_until_stockout <= 10:
            risk_category = "HIGH"
        elif days_until_stockout <= 18:
            risk_category = "MEDIUM"
        else:
            risk_category = "LOW"

        reason_parts = [
            f"Current stock is {inv.current_stock:.0f} {med.unit} vs forecast demand {forecast_daily_rounded:.1f}/day ({trend_label.lower()} trend)."
        ]
        if is_outbreak:
            reason_parts.append(f"Simulated outbreak multiplier ({outbreak_multiplier:.2f}x) applied.")
        if inv.current_stock < inv.safety_stock:
            reason_parts.append(f"Below safety stock ({inv.safety_stock:.0f} {med.unit}).")

        results.append(
            {
                "inventory_id": inv.id,
                "facility_id": fac.id,
                "facility_name": fac.name,
                "medicine_id": med.id,
                "medicine_name": med.name,
                "criticality": med.criticality,
                "current_stock": round(inv.current_stock, 1),
                "safety_stock": round(inv.safety_stock, 1),
                "forecast_daily_consumption": forecast_daily_rounded,
                "uncertainty_range": [lower_daily, upper_daily],
                "days_until_stockout": days_until_stockout,
                "predicted_stockout_date": predicted_stockout_date,
                "risk_category": risk_category,
                "demand_trend": trend_label,
                "is_outbreak_simulated": is_outbreak,
                "reason": " ".join(reason_parts),
            }
        )

    # Sort highest risk first
    risk_order = {"CRITICAL": 0, "HIGH": 1, "MEDIUM": 2, "LOW": 3}
    results.sort(key=lambda x: (risk_order.get(x["risk_category"], 4), x["days_until_stockout"]))
    return results
