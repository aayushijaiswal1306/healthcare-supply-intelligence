from datetime import date, datetime, timedelta
import random
from sqlalchemy.orm import Session
from app.models.models import (
    Facility,
    Medicine,
    Inventory,
    MedicineBatch,
    HistoricalConsumption,
    Supplier,
    PurchaseOrder,
    TransportationRoute,
    StorageCondition,
)


def seed_database(db: Session, force: bool = False) -> bool:
    """
    Seed the SQLite database with realistic simulated healthcare supply chain data.
    Prevents duplicate seeding unless force=True (used by demo reset).
    """
    if not force and db.query(Facility).count() > 0:
        return False

    if force:
        # Clear all tables in dependency order
        from app.models.models import (
            SimulationResult,
            SimulationScenario,
            RedistributionProposal,
        )
        db.query(SimulationResult).delete()
        db.query(SimulationScenario).delete()
        db.query(RedistributionProposal).delete()
        db.query(StorageCondition).delete()
        db.query(PurchaseOrder).delete()
        db.query(TransportationRoute).delete()
        db.query(HistoricalConsumption).delete()
        db.query(MedicineBatch).delete()
        db.query(Inventory).delete()
        db.query(Supplier).delete()
        db.query(Medicine).delete()
        db.query(Facility).delete()
        db.commit()

    rng = random.Random(42)
    today = date.today()

    # 1. 11 Healthcare Facilities (realistic regional coordinates)
    facilities_data = [
        ("Central Metro General Hospital", "CMGH-01", "Tertiary Hospital", "Central", 28.6139, 77.2090, 650, True),
        ("Northside Medical Center", "NSMC-02", "Tertiary Hospital", "North", 28.7041, 77.1025, 480, True),
        ("Eastview Regional Hub", "EVRH-03", "Regional Hub", "East", 28.6304, 77.3178, 800, True),
        ("South Valley District Hospital", "SVDH-04", "District Hospital", "South", 28.5245, 77.2066, 320, True),
        ("Westgate Community Hospital", "WGCH-05", "District Hospital", "West", 28.6219, 77.0878, 260, True),
        ("Riverfront Trauma & Care", "RFTC-06", "Tertiary Hospital", "Central", 28.6505, 77.2300, 400, True),
        ("Highland Rural Clinic", "HLRC-07", "Community Clinic", "North", 28.7550, 77.1850, 120, False),
        ("Lakeside Memorial Hospital", "LSMH-08", "District Hospital", "South", 28.4890, 77.1350, 290, True),
        ("Sunridge Medical Institute", "SRMI-09", "Tertiary Hospital", "East", 28.5820, 77.3650, 520, True),
        ("Greenfield Health Center", "GFHC-10", "Community Clinic", "West", 28.5600, 77.0400, 150, True),
        ("Apex Regional Supply Depot", "ARSD-11", "Regional Hub", "Central", 28.6692, 77.1650, 900, True),
    ]

    facilities = []
    for name, code, ftype, region, lat, lon, beds, cold in facilities_data:
        f = Facility(
            name=name,
            code=code,
            facility_type=ftype,
            region=region,
            latitude=lat,
            longitude=lon,
            bed_capacity=beds,
            is_cold_chain_capable=cold,
        )
        db.add(f)
        facilities.append(f)
    db.flush()

    # 2. 18 Essential Medicines
    medicines_data = [
        ("Amoxicillin 500mg", "Amoxicillin", "Antibiotic", "capsules", "CRITICAL", 2.0, False, None, None, 0.45, 540),
        ("Insulin Glargine 100U/mL", "Insulin Glargine", "Endocrine", "vials", "CRITICAL", 2.0, True, 2.0, 8.0, 18.50, 365),
        ("Ceftriaxone 1g IV", "Ceftriaxone", "Antibiotic", "vials", "CRITICAL", 2.0, False, None, None, 4.20, 730),
        ("Paracetamol 500mg", "Acetaminophen", "Analgesic", "tablets", "HIGH", 1.5, False, None, None, 0.12, 900),
        ("Epinephrine 1mg/mL", "Epinephrine", "Emergency", "ampoules", "CRITICAL", 2.0, False, None, None, 3.80, 365),
        ("Azithromycin 250mg", "Azithromycin", "Antibiotic", "tablets", "HIGH", 1.5, False, None, None, 0.85, 730),
        ("Heparin Sodium 5000U", "Heparin", "Anticoagulant", "vials", "CRITICAL", 2.0, True, 2.0, 8.0, 6.40, 365),
        ("Salbutamol Inhaler 100mcg", "Albuterol", "Respiratory", "inhalers", "HIGH", 1.5, False, None, None, 5.10, 540),
        ("Metformin 500mg", "Metformin", "Endocrine", "tablets", "MEDIUM", 1.0, False, None, None, 0.18, 900),
        ("Atorvastatin 20mg", "Atorvastatin", "Cardiovascular", "tablets", "MEDIUM", 1.0, False, None, None, 0.30, 730),
        ("Oxytocin 10IU/mL", "Oxytocin", "Maternal", "ampoules", "CRITICAL", 2.0, True, 2.0, 8.0, 2.10, 365),
        ("Vancomycin 1g IV", "Vancomycin", "Antibiotic", "vials", "HIGH", 1.5, False, None, None, 11.20, 540),
        ("Oseltamivir 75mg", "Oseltamivir", "Antiviral", "capsules", "HIGH", 1.5, False, None, None, 2.90, 730),
        ("Omeprazole 20mg", "Omeprazole", "Gastrointestinal", "capsules", "LOW", 0.8, False, None, None, 0.22, 900),
        ("Furosemide 40mg", "Furosemide", "Cardiovascular", "tablets", "MEDIUM", 1.0, False, None, None, 0.25, 730),
        ("Tetanus Toxoid Vaccine", "Tetanus Toxoid", "Vaccine", "doses", "HIGH", 1.5, True, 2.0, 8.0, 1.95, 365),
        ("Morphine Sulfate 10mg/mL", "Morphine", "Analgesic", "ampoules", "HIGH", 1.5, False, None, None, 4.50, 540),
        ("Ringer's Lactate 500mL", "Lactated Ringer", "IV Fluid", "bags", "CRITICAL", 2.0, False, None, None, 1.60, 730),
    ]

    medicines = []
    for name, gen, cat, unit, crit, weight, cold, tmin, tmax, cost, shelf in medicines_data:
        m = Medicine(
            name=name,
            generic_name=gen,
            category=cat,
            unit=unit,
            criticality=crit,
            criticality_weight=weight,
            requires_cold_chain=cold,
            min_temp_c=tmin,
            max_temp_c=tmax,
            unit_cost=cost,
            shelf_life_days=shelf,
        )
        db.add(m)
        medicines.append(m)
    db.flush()

    # 3. Inventory & Batches & 180 days Historical Consumption
    # Create intentional profiles:
    # Hubs (EVRH-03, ARSD-11) and some tertiary hospitals have SURPLUS
    # South Valley (SVDH-04), Highland Rural (HLRC-07), Westgate (WGCH-05) have LOW/CRITICAL stock for key medicines
    # Others are HEALTHY
    for f_idx, fac in enumerate(facilities):
        for m_idx, med in enumerate(medicines):
            base_daily = rng.uniform(12.0, 45.0) * (fac.bed_capacity / 350.0)
            base_daily = round(max(5.0, base_daily), 1)
            safety_stock = round(base_daily * 5.0, 0)
            reorder_point = round(base_daily * 10.0, 0)
            max_cap = round(base_daily * 60.0, 0)

            # Determine stock profile
            if fac.facility_type == "Regional Hub" or (f_idx in (0, 8) and m_idx % 2 == 0):
                # Surplus
                days_cover = rng.uniform(28.0, 45.0)
            elif f_idx in (3, 6) and m_idx < 8:
                # Critical stock (2 to 4 days cover)
                days_cover = rng.uniform(2.0, 4.2)
            elif f_idx in (4, 7) and m_idx < 10:
                # Low stock (5 to 8 days cover)
                days_cover = rng.uniform(5.0, 8.5)
            else:
                # Healthy (14 to 24 days cover)
                days_cover = rng.uniform(14.0, 24.0)

            current_stock = round(base_daily * days_cover, 0)

            inv = Inventory(
                facility_id=fac.id,
                medicine_id=med.id,
                current_stock=current_stock,
                safety_stock=safety_stock,
                reorder_point=reorder_point,
                max_capacity=max_cap,
                avg_daily_consumption=base_daily,
            )
            db.add(inv)

            # Create 2 batches per facility-medicine
            b1_qty = round(current_stock * 0.4, 0)
            b2_qty = max(0.0, current_stock - b1_qty)

            # Make some batches near expiry (18 to 40 days) at surplus facilities for Expiry Rescue
            if (fac.facility_type == "Regional Hub" or f_idx == 8) and m_idx % 3 == 0:
                exp1 = today + timedelta(days=rng.randint(18, 38))
            else:
                exp1 = today + timedelta(days=rng.randint(75, 220))
            exp2 = today + timedelta(days=rng.randint(240, 450))

            if b1_qty > 0:
                db.add(
                    MedicineBatch(
                        batch_number=f"B-{fac.code[:4]}-{med.id:02d}-A",
                        facility_id=fac.id,
                        medicine_id=med.id,
                        quantity=b1_qty,
                        manufactured_date=today - timedelta(days=180),
                        expiry_date=exp1,
                    )
                )
            if b2_qty > 0:
                db.add(
                    MedicineBatch(
                        batch_number=f"B-{fac.code[:4]}-{med.id:02d}-B",
                        facility_id=fac.id,
                        medicine_id=med.id,
                        quantity=b2_qty,
                        manufactured_date=today - timedelta(days=60),
                        expiry_date=exp2,
                    )
                )

            # 180 days historical consumption (6 months)
            # Add slight upward trend for first 4 medicines
            trend = 0.0015 if m_idx < 4 else 0.0002
            for d_ago in range(180, 0, -1):
                rec_date = today - timedelta(days=d_ago)
                day_factor = 1.0 + trend * (180 - d_ago)
                noise = rng.gauss(1.0, 0.14)
                qty = round(max(1.0, base_daily * day_factor * noise), 1)
                db.add(
                    HistoricalConsumption(
                        facility_id=fac.id,
                        medicine_id=med.id,
                        record_date=rec_date,
                        quantity_consumed=qty,
                    )
                )

    # 4. Suppliers
    suppliers_data = [
        ("MedCore Pharma Logistics", "Central", 3.5, 0.08, 0.97, 94.0, 60, 55),
        ("BioLife Supply Group", "North", 5.0, 0.15, 0.92, 86.0, 45, 38),
        ("Apex Global Generics", "East", 4.0, 0.10, 0.95, 91.0, 52, 47),
        ("SwiftCare Medical Distributors", "South", 7.0, 0.28, 0.84, 74.0, 35, 25),
    ]
    suppliers = []
    for name, reg, lead, dfreq, fulf, rel, tot, ontime in suppliers_data:
        s = Supplier(
            name=name,
            region=reg,
            avg_lead_time_days=lead,
            delay_frequency=dfreq,
            fulfilment_rate=fulf,
            reliability_score=rel,
            total_orders=tot,
            on_time_orders=ontime,
        )
        db.add(s)
        suppliers.append(s)
    db.flush()

    # 5. Incoming Purchase Orders
    po_configs = [
        (facilities[3].id, medicines[0].id, suppliers[0].id, 350.0, 3),
        (facilities[6].id, medicines[1].id, suppliers[1].id, 180.0, 5),
        (facilities[4].id, medicines[2].id, suppliers[2].id, 260.0, 4),
        (facilities[7].id, medicines[4].id, suppliers[3].id, 200.0, 6),
        (facilities[0].id, medicines[6].id, suppliers[0].id, 300.0, 2),
    ]
    for idx, (fid, mid, sid, qty, eta_days) in enumerate(po_configs, start=1):
        db.add(
            PurchaseOrder(
                order_number=f"PO-2026-{idx:04d}",
                facility_id=fid,
                medicine_id=mid,
                supplier_id=sid,
                quantity=qty,
                order_date=today - timedelta(days=2),
                expected_delivery_date=today + timedelta(days=eta_days),
                status="IN_TRANSIT",
                reason="Scheduled replenishment",
            )
        )

    # 6. Transportation Routes (bidirectional graph with alternative paths)
    # Indices: 0=CMGH, 1=NSMC, 2=EVRH, 3=SVDH, 4=WGCH, 5=RFTC, 6=HLRC, 7=LSMH, 8=SRMI, 9=GFHC, 10=ARSD
    route_edges = [
        (0, 1, 16.5, 1.0),
        (0, 2, 14.0, 1.0),
        (0, 3, 12.5, 1.0),
        (0, 4, 15.0, 1.0),
        (0, 5, 6.2, 0.5),
        (0, 10, 8.5, 0.5),
        (1, 6, 11.0, 1.0),
        (1, 10, 9.0, 1.0),
        (2, 5, 11.5, 1.0),
        (2, 8, 9.8, 1.0),
        (2, 3, 21.0, 1.5),
        (3, 7, 10.5, 1.0),
        (3, 8, 18.5, 1.5),
        (4, 9, 10.2, 1.0),
        (4, 10, 11.5, 1.0),
        (5, 10, 7.8, 0.5),
        (7, 9, 13.5, 1.5),
        (8, 7, 24.0, 2.0),
    ]
    for u, v, dist, tdays in route_edges:
        db.add(
            TransportationRoute(
                source_facility_id=facilities[u].id,
                target_facility_id=facilities[v].id,
                distance_km=dist,
                travel_time_days=tdays,
                is_blocked=False,
                road_condition="CLEAR",
                cold_chain_supported=True,
            )
        )

    # 7. Storage Conditions (Cold-Chain Monitoring)
    for f_idx, fac in enumerate(facilities):
        if not fac.is_cold_chain_capable:
            continue
        temp = 4.5
        status = "NORMAL"
        if f_idx == 3:
            temp = 9.4
            status = "CRITICAL"
        elif f_idx == 7:
            temp = 7.8
            status = "WARNING"
        else:
            temp = round(rng.uniform(3.2, 6.1), 1)
        db.add(
            StorageCondition(
                facility_id=fac.id,
                unit_name="Cold Room A",
                required_min_c=2.0,
                required_max_c=8.0,
                current_temp_c=temp,
                status=status,
            )
        )

    db.commit()
    return True
