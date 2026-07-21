"""
Unit tests for Spatial Haversine Engine, Monte Carlo ETA Simulator, and REST API.
"""

import pytest
import numpy as np
from fastapi.testclient import TestClient

from app.analytics.spatial_engine import calculate_haversine_distance_vectorized, calculate_fleet_spatial_risk
from app.analytics.eta_monte_carlo import run_monte_carlo_eta_simulation
from app.main import app

client = TestClient(app)

def test_haversine_distance():
    # Distance between Dubai Jebel Ali (24.9857, 55.0683) and Dammam (26.5400, 50.1500) is approx 280 NM
    dist_nm = calculate_haversine_distance_vectorized(
        lat1=np.array([24.9857]), lng1=np.array([55.0683]),
        lat2=np.array([26.5400]), lng2=np.array([50.1500])
    )
    assert 250.0 <= dist_nm[0] <= 320.0

def test_fleet_spatial_risk():
    res = calculate_fleet_spatial_risk(
        origin_lats=np.array([24.9857, 21.4683]),
        origin_lngs=np.array([55.0683, 39.1633]),
        dest_lats=np.array([26.5400, 22.5283]),
        dest_lngs=np.array([50.1500, 39.1083]),
        speeds_knots=np.array([18.5, 12.0]),
        weather_severity=np.array([0.10, 0.70]),
        port_congestion_index=np.array([0.20, 0.60]),
        cargo_values_usd=np.array([1000000.0, 2000000.0])
    )
    assert len(res["distances_nm"]) == 2
    assert res["risk_scores"][1] > res["risk_scores"][0] # Higher weather/congestion = higher risk score

def test_monte_carlo_eta_simulation():
    mc = run_monte_carlo_eta_simulation(
        distance_nm=300.0, speed_knots=15.0,
        weather_severity=0.30, port_congestion_index=0.40,
        cargo_value_usd=1000000.0, num_simulations=1000
    )
    assert mc["num_simulations"] == 1000
    assert mc["avg_simulated_hours"] >= mc["nominal_hours"]
    assert len(mc["histogram"]) > 0

def test_api_health():
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"

def test_api_sample_routes():
    response = client.get("/api/v1/routes/sample")
    assert response.status_code == 200
    data = response.json()
    assert data["total_routes"] > 0
    assert len(data["routes"]) == data["total_routes"]
