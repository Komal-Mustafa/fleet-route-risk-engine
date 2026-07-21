"""
10,000-Trial Vectorized Monte Carlo ETA Delay Simulator using NumPy arrays.
"""

import numpy as np
from typing import Dict, Any, List

def run_monte_carlo_eta_simulation(
    distance_nm: float,
    speed_knots: float,
    weather_severity: float,
    port_congestion_index: float,
    cargo_value_usd: float,
    num_simulations: int = 10000,
    seed: int = 42
) -> Dict[str, Any]:
    """
    Simulates `num_simulations` stochastic transit trajectories considering sea state,
    vessel speed jitter, port anchorage queues, and border customs delays.
    """
    rng = np.random.default_rng(seed)

    nominal_hours = distance_nm / max(speed_knots, 1.0)
    
    # 1. Stochastic Speed Jitter (Sea state & wave drag reduces speed randomly)
    speed_factor = rng.normal(loc=1.0 - (weather_severity * 0.20), scale=0.08, size=num_simulations)
    speed_factor = np.clip(speed_factor, 0.5, 1.2)
    effective_speed = speed_knots * speed_factor

    simulated_transit_hours = distance_nm / effective_speed

    # 2. Port Anchorage & Customs Delay (Hours) - Skewed Log-Normal distribution
    congestion_mean_delay = port_congestion_index * 24.0 # up to 24h delay
    anchorage_delay = rng.lognormal(
        mean=np.log(max(congestion_mean_delay, 0.5)),
        sigma=0.5,
        size=num_simulations
    )

    total_simulated_hours = simulated_transit_hours + anchorage_delay

    # 3. Delay & Financial Loss Calculation
    delay_hours = np.maximum(total_simulated_hours - nominal_hours, 0.0)
    delay_probability = float(np.sum(delay_hours > 3.0) / num_simulations)

    avg_delay_hours = float(np.mean(delay_hours))
    p90_delay_hours = float(np.percentile(delay_hours, 90))
    p99_delay_hours = float(np.percentile(delay_hours, 99))

    # Daily demurrage / delay penalty rate (approx 0.5% of cargo value + $5,000 vessel charter penalty per day)
    hourly_penalty = (cargo_value_usd * 0.005 / 24.0) + (5000.0 / 24.0)
    expected_delay_penalty = avg_delay_hours * hourly_penalty

    # 4. Histogram Generation for UI Charts
    hist_counts, bin_edges = np.histogram(total_simulated_hours, bins=20)
    histogram_data = []
    for i in range(len(hist_counts)):
        b_start = float(bin_edges[i])
        b_end = float(bin_edges[i+1])
        b_mid = (b_start + b_end) / 2.0
        histogram_data.append({
            "bin": f"{int(b_start)}h-{int(b_end)}h",
            "bin_middle": round(b_mid, 1),
            "frequency": int(hist_counts[i]),
            "is_delayed_zone": bool(b_mid > nominal_hours + 3.0)
        })

    return {
        "num_simulations": num_simulations,
        "nominal_hours": round(nominal_hours, 1),
        "avg_simulated_hours": round(float(np.mean(total_simulated_hours)), 1),
        "p90_transit_hours": round(float(np.percentile(total_simulated_hours, 90)), 1),
        "delay_probability_percent": round(delay_probability * 100.0, 1),
        "avg_delay_hours": round(avg_delay_hours, 1),
        "p90_delay_hours": round(p90_delay_hours, 1),
        "p99_delay_hours": round(p99_delay_hours, 1),
        "expected_delay_penalty_usd": round(expected_delay_penalty, 2),
        "histogram": histogram_data
    }
