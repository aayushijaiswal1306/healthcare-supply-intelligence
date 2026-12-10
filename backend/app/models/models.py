from datetime import datetime, date
from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    Boolean,
    Date,
    DateTime,
    ForeignKey,
    Text,
    JSON,
)
from sqlalchemy.orm import relationship
from app.database import Base


class Facility(Base):
    __tablename__ = "facilities"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(150), nullable=False, unique=True)
    code = Column(String(30), nullable=False, unique=True)
    facility_type = Column(String(50), nullable=False)  # Tertiary Hospital, District Hospital, Community Clinic, Regional Hub
    region = Column(String(80), nullable=False)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    bed_capacity = Column(Integer, default=200)
    is_cold_chain_capable = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    inventories = relationship("Inventory", back_populates="facility", cascade="all, delete-orphan")
    batches = relationship("MedicineBatch", back_populates="facility", cascade="all, delete-orphan")
    consumptions = relationship("HistoricalConsumption", back_populates="facility", cascade="all, delete-orphan")
    purchase_orders = relationship("PurchaseOrder", back_populates="facility", cascade="all, delete-orphan")
    storage_conditions = relationship("StorageCondition", back_populates="facility", cascade="all, delete-orphan")


class Medicine(Base):
    __tablename__ = "medicines"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(150), nullable=False, unique=True)
    generic_name = Column(String(150), nullable=False)
    category = Column(String(80), nullable=False)  # Antibiotic, Analgesic, Insulin, Vaccine, Antiviral, Cardiovascular, etc.
    unit = Column(String(40), nullable=False, default="units")
    criticality = Column(String(30), nullable=False, default="HIGH")  # CRITICAL, HIGH, MEDIUM, LOW
    criticality_weight = Column(Float, nullable=False, default=1.5)
    requires_cold_chain = Column(Boolean, default=False)
    min_temp_c = Column(Float, nullable=True)
    max_temp_c = Column(Float, nullable=True)
    unit_cost = Column(Float, nullable=False, default=10.0)
    shelf_life_days = Column(Integer, default=365)
    created_at = Column(DateTime, default=datetime.utcnow)

    inventories = relationship("Inventory", back_populates="medicine", cascade="all, delete-orphan")
    batches = relationship("MedicineBatch", back_populates="medicine", cascade="all, delete-orphan")
    consumptions = relationship("HistoricalConsumption", back_populates="medicine", cascade="all, delete-orphan")


class Inventory(Base):
    __tablename__ = "inventory"

    id = Column(Integer, primary_key=True, index=True)
    facility_id = Column(Integer, ForeignKey("facilities.id"), nullable=False)
    medicine_id = Column(Integer, ForeignKey("medicines.id"), nullable=False)
    current_stock = Column(Float, nullable=False, default=0.0)
    safety_stock = Column(Float, nullable=False, default=100.0)
    reorder_point = Column(Float, nullable=False, default=200.0)
    max_capacity = Column(Float, nullable=False, default=2000.0)
    avg_daily_consumption = Column(Float, nullable=False, default=20.0)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    facility = relationship("Facility", back_populates="inventories")
    medicine = relationship("Medicine", back_populates="inventories")


class MedicineBatch(Base):
    __tablename__ = "medicine_batches"

    id = Column(Integer, primary_key=True, index=True)
    batch_number = Column(String(60), nullable=False, index=True)
    facility_id = Column(Integer, ForeignKey("facilities.id"), nullable=False)
    medicine_id = Column(Integer, ForeignKey("medicines.id"), nullable=False)
    quantity = Column(Float, nullable=False)
    manufactured_date = Column(Date, nullable=False)
    expiry_date = Column(Date, nullable=False)
    is_quarantined = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    facility = relationship("Facility", back_populates="batches")
    medicine = relationship("Medicine", back_populates="batches")


class HistoricalConsumption(Base):
    __tablename__ = "historical_consumption"

    id = Column(Integer, primary_key=True, index=True)
    facility_id = Column(Integer, ForeignKey("facilities.id"), nullable=False)
    medicine_id = Column(Integer, ForeignKey("medicines.id"), nullable=False)
    record_date = Column(Date, nullable=False, index=True)
    quantity_consumed = Column(Float, nullable=False)

    facility = relationship("Facility", back_populates="consumptions")
    medicine = relationship("Medicine", back_populates="consumptions")


class Supplier(Base):
    __tablename__ = "suppliers"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(150), nullable=False, unique=True)
    region = Column(String(80), nullable=False)
    avg_lead_time_days = Column(Float, nullable=False, default=5.0)
    delay_frequency = Column(Float, nullable=False, default=0.12)  # 0.0 to 1.0
    fulfilment_rate = Column(Float, nullable=False, default=0.94)  # 0.0 to 1.0
    reliability_score = Column(Float, nullable=False, default=88.0)  # 0 to 100
    total_orders = Column(Integer, default=40)
    on_time_orders = Column(Integer, default=35)
    created_at = Column(DateTime, default=datetime.utcnow)

    purchase_orders = relationship("PurchaseOrder", back_populates="supplier", cascade="all, delete-orphan")


class PurchaseOrder(Base):
    __tablename__ = "purchase_orders"

    id = Column(Integer, primary_key=True, index=True)
    order_number = Column(String(60), nullable=False, unique=True)
    facility_id = Column(Integer, ForeignKey("facilities.id"), nullable=False)
    medicine_id = Column(Integer, ForeignKey("medicines.id"), nullable=False)
    supplier_id = Column(Integer, ForeignKey("suppliers.id"), nullable=False)
    quantity = Column(Float, nullable=False)
    order_date = Column(Date, nullable=False)
    expected_delivery_date = Column(Date, nullable=False)
    status = Column(String(30), nullable=False, default="IN_TRANSIT")  # PENDING, IN_TRANSIT, DELIVERED, DELAYED, RECOMMENDED
    reason = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    facility = relationship("Facility", back_populates="purchase_orders")
    medicine = relationship("Medicine")
    supplier = relationship("Supplier", back_populates="purchase_orders")


class TransportationRoute(Base):
    __tablename__ = "transportation_routes"

    id = Column(Integer, primary_key=True, index=True)
    source_facility_id = Column(Integer, ForeignKey("facilities.id"), nullable=False)
    target_facility_id = Column(Integer, ForeignKey("facilities.id"), nullable=False)
    distance_km = Column(Float, nullable=False)
    travel_time_days = Column(Float, nullable=False)
    is_blocked = Column(Boolean, default=False)
    road_condition = Column(String(40), default="CLEAR")  # CLEAR, CONGESTED, BLOCKED
    cold_chain_supported = Column(Boolean, default=True)

    source_facility = relationship("Facility", foreign_keys=[source_facility_id])
    target_facility = relationship("Facility", foreign_keys=[target_facility_id])


class RedistributionProposal(Base):
    __tablename__ = "redistribution_proposals"

    id = Column(Integer, primary_key=True, index=True)
    donor_facility_id = Column(Integer, ForeignKey("facilities.id"), nullable=False)
    recipient_facility_id = Column(Integer, ForeignKey("facilities.id"), nullable=False)
    medicine_id = Column(Integer, ForeignKey("medicines.id"), nullable=False)
    batch_id = Column(Integer, ForeignKey("medicine_batches.id"), nullable=True)
    quantity = Column(Float, nullable=False)
    route_path = Column(JSON, nullable=True)  # list of facility IDs/names
    travel_time_days = Column(Float, nullable=False)
    estimated_departure = Column(Date, nullable=False)
    estimated_arrival = Column(Date, nullable=False)
    status = Column(String(30), nullable=False, default="PENDING")  # PENDING, APPROVED, REJECTED, COMPLETED
    reason = Column(Text, nullable=False)
    expected_risk_reduction = Column(Float, nullable=False, default=0.0)
    created_at = Column(DateTime, default=datetime.utcnow)

    donor_facility = relationship("Facility", foreign_keys=[donor_facility_id])
    recipient_facility = relationship("Facility", foreign_keys=[recipient_facility_id])
    medicine = relationship("Medicine")
    batch = relationship("MedicineBatch")


class SimulationScenario(Base):
    __tablename__ = "simulation_scenarios"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), nullable=False)
    scenario_type = Column(String(40), nullable=False)  # BASELINE, DISRUPTED, REDISTRIBUTION_RECOVERY, PROCUREMENT_RECOVERY, COMBINED_RECOVERY
    duration_days = Column(Integer, nullable=False, default=30)
    demand_increase_pct = Column(Float, nullable=False, default=0.0)
    supplier_delay_days = Column(Integer, nullable=False, default=0)
    blocked_route_ids = Column(JSON, nullable=True)
    outbreak_medicine_ids = Column(JSON, nullable=True)
    outbreak_multiplier = Column(Float, nullable=False, default=1.0)
    created_at = Column(DateTime, default=datetime.utcnow)

    results = relationship("SimulationResult", back_populates="scenario", cascade="all, delete-orphan")


class SimulationResult(Base):
    __tablename__ = "simulation_results"

    id = Column(Integer, primary_key=True, index=True)
    scenario_id = Column(Integer, ForeignKey("simulation_scenarios.id"), nullable=False)
    stockout_events = Column(Integer, nullable=False, default=0)
    total_unmet_demand = Column(Float, nullable=False, default=0.0)
    hospitals_at_risk = Column(Integer, nullable=False, default=0)
    expired_quantity = Column(Float, nullable=False, default=0.0)
    procurement_required_qty = Column(Float, nullable=False, default=0.0)
    inventory_utilisation_pct = Column(Float, nullable=False, default=0.0)
    recovery_time_days = Column(Integer, nullable=False, default=0)
    daily_timeline = Column(JSON, nullable=True)
    facility_summary = Column(JSON, nullable=True)
    explanation = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    scenario = relationship("SimulationScenario", back_populates="results")


class StorageCondition(Base):
    __tablename__ = "storage_conditions"

    id = Column(Integer, primary_key=True, index=True)
    facility_id = Column(Integer, ForeignKey("facilities.id"), nullable=False)
    unit_name = Column(String(80), nullable=False)
    required_min_c = Column(Float, nullable=False)
    required_max_c = Column(Float, nullable=False)
    current_temp_c = Column(Float, nullable=False)
    status = Column(String(30), nullable=False, default="NORMAL")  # NORMAL, WARNING, CRITICAL
    recorded_at = Column(DateTime, default=datetime.utcnow)

    facility = relationship("Facility", back_populates="storage_conditions")
