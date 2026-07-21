"""
Vectorized Spatial Risk & Haversine Distance Calculation Engine using NumPy.
Computes nautical distances, optimal speeds, and spatial risk scores across fleet arrays.
"""

import numpy as np
from typing import Dict, Any, List

def calculate_haversine_distance_vectorized(
    lat1: np.ndarray,
    lng1: np.ndarray,
    lat2: np.ndarray,
    lng2: np.ndarray,
    in_nautical_miles: bool = True
) -> np.ndarray:
    """
    Computes Haversine great-circle distances across coordinate vectors using NumPy array broadcasting.
    Input shapes: (N,) or arrays of matching dimensions.
    Returns distance in Nautical Miles (1 NM = 1.852 km) or Kilometers.
    """
    # Convert degrees to radians
    phi1 = np.radians(np.asarray(lat1, dtype=np.float64))
    lam1 = np.radians(np.asarray(lng1, dtype=np.float64))
    phi2 = np.radians(np.asarray(lat2, dtype=np.float64))
    lam2 = np.radians(np.asarray(lng2, dtype=np.float64))

    dphi = phi2 - phi1
    dlam = lam2 - lam1

    # Haversine formula: a = sin^2(dphi/2) + cos(phi1)*cos(phi2)*sin^2(dlam/2)
    a = (np.sin(dphi / 2.0) ** 2) + (np.cos(phi1) * np.cos(phi2) * (np.sin(dlam / 2.0) ** 2))
    c = 2.0 * np.arcsin(np.sqrt(np.clip(a, 0.0, 1.0)))

    # Earth radius: 6371 km = ~3440.065 Nautical Miles
    radius = 3440.065 if in_nautical_miles else 6371.0
    distances = radius * c
    return distances


def calculate_fleet_spatial_risk(
    origin_lats: np.ndarray,
    origin_lngs: np.ndarray,
    dest_lats: np.ndarray,
    dest_lngs: np.ndarray,
    speeds_knots: np.ndarray,
    weather_severity: np.ndarray,
    port_congestion_index: np.ndarray,
    cargo_values_usd: np.ndarray
) -> Dict[str, np.ndarray]:
    """
    Evaluates spatial route risks across fleet vectors.
    Returns:
    - distances_nm
    - estimated_transit_hours
    - route_risk_scores (0.0 to 100.0)
    - status ('OPTIMAL', 'MODERATE_DELAY', 'HIGH_RISK_HAZARD')
    """
    o_lat = np.asarray(origin_lats, dtype=np.float64)
    o_lng = np.asarray(origin_lngs, dtype=np.float64)
    d_lat = np.asarray(dest_lats, dtype=np.float64)
    d_lng = np.asarray(dest_lngs, dtype=np.float64)
    speed = np.maximum(np.asarray(speeds_knots, dtype=np.float64), 1.0)
    weather = np.clip(np.asarray(weather_severity, dtype=np.float64), 0.0, 1.0)
    congestion = np.clip(np.asarray(port_congestion_index, dtype=np.float64), 0.0, 1.0)
    cargo_val = np.maximum(np.asarray(cargo_values_usd, dtype=np.float64), 0.0)

    # 1. Haversine Distances in Nautical Miles
    distances_nm = calculate_haversine_distance_vectorized(o_lat, o_lng, d_lat, d_lng, in_nautical_miles=True)

    # 2. Estimated Transit Hours under nominal speed
    transit_hours_nominal = distances_nm / speed

    # 3. Spatial Risk Score (0.0 to 100.0)
    # Composite risk = (Weather * 40) + (Congestion * 40) + (Speed Penalties * 20)
    speed_penalty = np.where(speed < 12.0, 0.8, np.where(speed > 24.0, 0.4, 0.1))
    risk_scores = (weather * 40.0) + (congestion * 40.0) + (speed_penalty * 20.0)
    risk_scores = np.clip(risk_scores, 5.0, 99.0)

    # 4. Status Flags
    status = np.where(risk_scores >= 65.0, "HIGH_RISK_HAZARD",
             np.where(risk_scores >= 35.0, "MODERATE_DELAY", "OPTIMAL"))

    return {
        "distances_nm": np.round(distances_nm, 1),
        "transit_hours_nominal": np.round(transit_hours_nominal, 1),
        "risk_scores": np.round(risk_scores, 1),
        "status": status
    }
