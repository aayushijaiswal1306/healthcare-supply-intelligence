from datetime import date, datetime
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field


class FacilityCreate(BaseModel):
    name: str
    code: str
    facility_type: str = "District Hospital"
    region: str = "Central"
    latitude: float
    longitude: float
    bed_capacity: int = 200
    is_cold_chain_capable: bool = True


class FacilityOut(BaseModel):
    id: int
    name: str
    code: str
    facility_type: str
    region: str
    latitude: float
    longitude: float
    bed_capacity: int
    is_cold_chain_capable: bool
    status: Optional[str] = "HEALTHY"

    class Config:
        from_attributes = True


class MedicineOut(BaseModel):
    id: int
    name: str
    generic_name: str
    category: str
    unit: str
    criticality: str
    criticality_weight: float
    requires_cold_chain: bool
    min_temp_c: Optional[float]
    max_temp_c: Optional[float]
    unit_cost: float
    shelf_life_days: int

    class Config:
        from_attributes = True


class InventoryUpdate(BaseModel):
    current_stock: Optional[float] = Field(None, ge=0)
    safety_stock: Optional[float] = Field(None, ge=0)
    reorder_point: Optional[float] = Field(None, ge=0)


class InventoryOut(BaseModel):
    id: int
    facility_id: int
    facility_name: str
    medicine_id: int
    medicine_name: str
    criticality: str
    current_stock: float
    safety_stock: float
    reorder_point: float
    max_capacity: float
    avg_daily_consumption: float
    days_of_cover: float
    status: str


class PredictionRunRequest(BaseModel):
    outbreak_medicine_ids: Optional[List[int]] = None
    outbreak_multiplier: float = Field(1.0, ge=1.0, le=5.0)
    horizon_days: int = Field(30, ge=7, le=90)


class SimulationRunRequest(BaseModel):
    name: str = "Custom Simulation"
    scenario_type: str = "DISRUPTED"  # BASELINE, DISRUPTED, REDISTRIBUTION_RECOVERY, PROCUREMENT_RECOVERY, COMBINED_RECOVERY
    duration_days: int = Field(30, ge=5, le=90)
    demand_increase_pct: float = Field(0.0, ge=0.0, le=300.0)
    supplier_delay_days: int = Field(0, ge=0, le=60)
    blocked_route_ids: List[int] = Field(default_factory=list)
    outbreak_medicine_ids: List[int] = Field(default_factory=list)
    outbreak_multiplier: float = Field(1.0, ge=1.0, le=5.0)


class ScenarioCompareRequest(BaseModel):
    duration_days: int = Field(30, ge=5, le=90)
    demand_increase_pct: float = Field(75.0, ge=0.0, le=300.0)
    supplier_delay_days: int = Field(9, ge=0, le=60)
    blocked_route_ids: List[int] = Field(default_factory=list)
    outbreak_medicine_ids: List[int] = Field(default_factory=list)
    outbreak_multiplier: float = Field(1.0, ge=1.0, le=5.0)


class RouteOptimiseRequest(BaseModel):
    source_facility_id: int
    target_facility_id: int
    blocked_route_ids: List[int] = Field(default_factory=list)
