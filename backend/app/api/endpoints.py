"""
FastAPI REST Endpoints for Fleet Route Risk Engine & CSV Ingestion.
"""

from fastapi import APIRouter, UploadFile, File, Form, HTTPException, Query
import pandas as pd
import numpy as np
import io
import json
from typing import Optional, List, Dict, Any

from app.models.schemas import (
    RouteInput,
    RouteOutput,
    BatchRouteResponse,
    CsvFleetUploadResponse
)
from app.analytics.spatial_engine import calculate_fleet_spatial_risk
from app.analytics.eta_monte_carlo import run_monte_carlo_eta_simulation
from app.data.sample_routes import SAMPLE_FLEET_ROUTES

router = APIRouter(prefix="/api/v1", tags=["Fleet Route Risk Analytics"])


@router.get("/health")
def health():
    return {"status": "healthy", "service": "Fleet Route Risk Engine API", "version": "1.0.0"}


@router.get("/routes/sample", response_model=BatchRouteResponse)
def get_sample_routes():
    """Fetches sample GCC maritime & overland trade routes with spatial risk analytics."""
    routes = [RouteInput(**r) for r in SAMPLE_FLEET_ROUTES]
    return _process_route_batch(routes)


@router.post("/routes/upload-csv", response_model=CsvFleetUploadResponse)
async def upload_fleet_csv(file: UploadFile = File(...)):
    """Ingests custom fleet CSV file and evaluates spatial Haversine distances, route risks & ETA simulations."""
    if not file.filename.endswith(('.csv', '.txt')):
        raise HTTPException(status_code=400, detail="Only .csv and text files are supported.")

    content = await file.read()
    try:
        df = pd.read_csv(io.BytesIO(content))
    except Exception:
        try:
            df = pd.read_csv(io.BytesIO(content), sep=None, engine='python')
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"Failed to parse CSV file: {str(e)}")

    if df.empty:
        raise HTTPException(status_code=400, detail="Uploaded CSV file is empty.")

    cols_lower = {col.lower().strip().replace(" ", "_"): col for col in df.columns}

    v_id = cols_lower.get('vessel_id', cols_lower.get('id', cols_lower.get('vehicle_id', df.columns[0])))
    v_name = cols_lower.get('vessel_name', cols_lower.get('name', cols_lower.get('ship_name', df.columns[0])))
    cargo = cols_lower.get('cargo_type', cols_lower.get('cargo', cols_lower.get('type', df.columns[0])))
    o_name = cols_lower.get('origin_name', cols_lower.get('origin', cols_lower.get('from', df.columns[0])))
    o_lat = cols_lower.get('origin_lat', cols_lower.get('o_lat', df.columns[0]))
    o_lng = cols_lower.get('origin_lng', cols_lower.get('o_lng', df.columns[0]))
    d_name = cols_lower.get('dest_name', cols_lower.get('dest', cols_lower.get('to', df.columns[0])))
    d_lat = cols_lower.get('dest_lat', cols_lower.get('d_lat', df.columns[0]))
    d_lng = cols_lower.get('dest_lng', cols_lower.get('d_lng', df.columns[0]))
    speed_col = cols_lower.get('speed_knots', cols_lower.get('speed', df.columns[0]))
    val_col = cols_lower.get('cargo_value_usd', cols_lower.get('value', df.columns[0]))

    def _safe_float(val, default_val: float) -> float:
        try:
            n = float(pd.to_numeric(val, errors='coerce'))
            return default_val if np.isnan(n) else n
        except Exception:
            return default_val

    routes_input: List[RouteInput] = []
    for idx, row in df.iterrows():
        try:
            routes_input.append(RouteInput(
                vessel_id=str(row.get(v_id, f"VESSEL-{idx+1}")),
                vessel_name=str(row.get(v_name, f"Vessel {idx+1}")),
                cargo_type=str(row.get(cargo, "General Cargo")),
                origin_name=str(row.get(o_name, "Jebel Ali")),
                origin_lat=_safe_float(row.get(o_lat), 24.9857),
                origin_lng=_safe_float(row.get(o_lng), 55.0683),
                dest_name=str(row.get(d_name, "Dammam")),
                dest_lat=_safe_float(row.get(d_lat), 26.5400),
                dest_lng=_safe_float(row.get(d_lng), 50.1500),
                speed_knots=max(_safe_float(row.get(speed_col), 16.0), 1.0),
                weather_severity=0.20,
                port_congestion_index=0.25,
                cargo_value_usd=max(_safe_float(row.get(val_col), 500000.0), 0.0)
            ))
        except Exception:
            continue

    if not routes_input:
        raise HTTPException(status_code=400, detail="No valid route rows could be parsed from the CSV.")

    batch_output = _process_route_batch(routes_input)
    return CsvFleetUploadResponse(
        filename=file.filename,
        total_routes_parsed=len(routes_input),
        analytics=batch_output
    )


def _process_route_batch(routes: List[RouteInput]) -> BatchRouteResponse:
    n = len(routes)
    o_lat = np.array([r.origin_lat for r in routes])
    o_lng = np.array([r.origin_lng for r in routes])
    d_lat = np.array([r.dest_lat for r in routes])
    d_lng = np.array([r.dest_lng for r in routes])
    speeds = np.array([r.speed_knots for r in routes])
    weathers = np.array([r.weather_severity for r in routes])
    congestions = np.array([r.port_congestion_index for r in routes])
    cargo_vals = np.array([r.cargo_value_usd for r in routes])

    spatial = calculate_fleet_spatial_risk(
        origin_lats=o_lat, origin_lngs=o_lng,
        dest_lats=d_lat, dest_lngs=d_lng,
        speeds_knots=speeds, weather_severity=weathers,
        port_congestion_index=congestions, cargo_values_usd=cargo_vals
    )

    outputs: List[RouteOutput] = []
    opt_count, mod_count, high_count = 0, 0, 0
    total_val, total_demurrage = 0.0, 0.0

    for i, r in enumerate(routes):
        st = str(spatial["status"][i])
        dist = float(spatial["distances_nm"][i])
        hours = float(spatial["transit_hours_nominal"][i])
        risk = float(spatial["risk_scores"][i])

        if st == "OPTIMAL": opt_count += 1
        elif st == "MODERATE_DELAY": mod_count += 1
        elif st == "HIGH_RISK_HAZARD": high_count += 1

        mc = run_monte_carlo_eta_simulation(
            distance_nm=dist, speed_knots=r.speed_knots,
            weather_severity=r.weather_severity, port_congestion_index=r.port_congestion_index,
            cargo_value_usd=r.cargo_value_usd, num_simulations=1000, seed=100+i
        )

        total_val += r.cargo_value_usd
        total_demurrage += mc["expected_delay_penalty_usd"]

        outputs.append(RouteOutput(
            **r.model_dump(),
            distance_nm=dist,
            transit_hours_nominal=hours,
            risk_score=risk,
            status=st,
            delay_probability_percent=mc["delay_probability_percent"],
            avg_delay_hours=mc["avg_delay_hours"],
            expected_delay_penalty_usd=mc["expected_delay_penalty_usd"]
        ))

    return BatchRouteResponse(
        total_routes=n,
        optimal_count=opt_count,
        moderate_delay_count=mod_count,
        high_risk_hazard_count=high_count,
        total_cargo_value_usd=round(total_val, 2),
        total_expected_demurrage_usd=round(total_demurrage, 2),
        routes=outputs
    )
