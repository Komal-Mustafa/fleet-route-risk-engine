"""
Pydantic v2 schemas for request/response validation.
"""

from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional

class RouteInput(BaseModel):
    vessel_id: str
    vessel_name: str
    cargo_type: Optional[str] = "General Cargo"
    origin_name: str
    origin_lat: float = Field(ge=-90.0, le=90.0)
    origin_lng: float = Field(ge=-180.0, le=180.0)
    dest_name: str
    dest_lat: float = Field(ge=-90.0, le=90.0)
    dest_lng: float = Field(ge=-180.0, le=180.0)
    speed_knots: float = Field(gt=0, default=16.0)
    weather_severity: float = Field(default=0.20, ge=0.0, le=1.0)
    port_congestion_index: float = Field(default=0.25, ge=0.0, le=1.0)
    cargo_value_usd: float = Field(default=500000.0, ge=0.0)

class RouteOutput(RouteInput):
    distance_nm: float
    transit_hours_nominal: float
    risk_score: float
    status: str
    delay_probability_percent: float
    avg_delay_hours: float
    expected_delay_penalty_usd: float

class BatchRouteResponse(BaseModel):
    total_routes: int
    optimal_count: int
    moderate_delay_count: int
    high_risk_hazard_count: int
    total_cargo_value_usd: float
    total_expected_demurrage_usd: float
    routes: List[RouteOutput]

class CsvFleetUploadResponse(BaseModel):
    filename: str
    total_routes_parsed: int
    analytics: BatchRouteResponse
