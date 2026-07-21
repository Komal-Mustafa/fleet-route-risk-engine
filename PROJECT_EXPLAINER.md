# Fleet & Logistics Route Risk Engine — Project Explainer & Technical Guide

Welcome to the comprehensive technical and educational guide for the **Real-Time Fleet & Logistics Route Risk Engine with Dynamic Geo-Spatial Mapping**. This document details the spatial mathematics, Haversine formula, 10,000-trial Monte Carlo ETA delay simulations, Leaflet.js cartography integration, and client pitch points.

---

## 1. Executive Summary: What Problem Does This Solve?

### In Plain English
Logistics operators, shipping lines, and supply chain managers in the Gulf and globally (DP World, Aramco Logistics, Agility, Maersk MENA) deal with real-time transit uncertainties:
- **Sea Jitter & Wave Drag**: Reduces vessel speeds unpredictable by 10-20%.
- **Port Anchorage Congestion**: Causes multi-day queueing at major ports like Jebel Ali, Dammam, and Jeddah.
- **Demurrage Penalties**: Delays result in thousands of dollars per hour in charter fees and late delivery fines.

This engine converts raw fleet coordinates and speed telemetry into **real-time spatial trajectories**, **route risk index scores**, and **empirical 10,000-trial ETA delay distributions**.

---

## 2. Mathematical & Spatial Formulations

### 1. Vectorized Haversine Great-Circle Distance ($d$)

The Haversine formula calculates the shortest distance over the earth's surface between two coordinate pairs $(\phi_1, \lambda_1)$ and $(\phi_2, \lambda_2)$:

$$a = \sin^2\left(\frac{\Delta \phi}{2}\right) + \cos(\phi_1) \cdot \cos(\phi_2) \cdot \sin^2\left(\frac{\Delta \lambda}{2}\right)$$
$$c = 2 \cdot \text{arcsin}\left(\sqrt{a}\right)$$
$$d = R \cdot c$$

*Where $R = 3440.065$ Nautical Miles (or $6371.0$ km).*

---

### 2. Spatial Route Risk Index Score ($R_{\text{score}}$)

Route Risk is evaluated on a composite scale of 0.0 to 100.0:

$$R_{\text{score}} = (\text{Weather Severity} \times 40.0) + (\text{Port Congestion Index} \times 40.0) + (\text{Speed Penalty} \times 20.0)$$

- **`OPTIMAL`**: Risk Score $< 35.0$
- **`MODERATE_DELAY`**: $35.0 \le \text{Risk Score} < 65.0$
- **`HIGH_RISK_HAZARD`**: Risk Score $\ge 65.0$

---

### 3. Vectorized 10,000-Trial Monte Carlo ETA Delay Simulation

To calculate empirical delay probabilities, we simulate 10,000 stochastic voyage realizations per vessel:

1. **Effective Speed Draw**:
   $$\text{Speed}_{\text{sim}} = \text{Speed}_{\text{nominal}} \cdot \mathcal{N}\left(1.0 - 0.20 \times \text{Weather}, \, 0.08\right)$$
2. **Transit Hours**:
   $$T_{\text{transit}} = \frac{d}{\text{Speed}_{\text{sim}}}$$
3. **Port Anchorage Delay (Skewed Log-Normal)**:
   $$T_{\text{anchorage}} \sim \text{LogNormal}\left(\mu = \ln(\text{Congestion} \times 24), \, \sigma = 0.5\right)$$
4. **Total Voyage Time & Demurrage**:
   $$T_{\text{total}} = T_{\text{transit}} + T_{\text{anchorage}}$$
   $$\text{Penalty USD} = \max(0, T_{\text{total}} - T_{\text{nominal}}) \times \text{Hourly Demurrage Rate}$$

---

## 3. Architecture & Cartography Tour

```
fleet-route-risk-engine/
├── index.html                   # Standalone Live Dashboard with Leaflet.js Cartography
├── test_fleet_dataset.csv      # Sample GCC maritime & overland route dataset
├── backend/
│   ├── app/
│   │   ├── analytics/
│   │   │   ├── spatial_engine.py    # NumPy vectorized Haversine distance matrix
│   │   │   └── eta_monte_carlo.py   # 10,000-trial Monte Carlo ETA delay simulator
│   │   ├── api/
│   │   │   └── endpoints.py    # FastAPI REST routes & CSV uploader
│   │   └── main.py             # FastAPI entry point
│   └── tests/
│       └── test_spatial_engine.py # Pytest unit test suite
```

### Cartography & Design System
- **Electric Cyan Design Palette**: Deep Cyber Navy background (`#0b0f19`), Electric Cyan accent (`#06b6d4` / `#22d3ee`), Emerald green optimal indicators, and Crimson hazard alerts.
- **Leaflet.js CartoDB Dark Matter**: High-density dark tiles rendering glowing origin-destination nodes and animated trajectory polylines.

---

## 4. Client Pitch & Interview Talking Points

1. **"What value does this bring to a logistics client?"**
   > *"It gives logistics managers real-time visibility over their entire fleet, predicting delayed arrivals hours before they occur and quantifying expected demurrage penalties in dollars."*

2. **"Why use Leaflet.js and vectorized NumPy instead of simple spreadsheet formulas?"**
   > *"Geospatial calculations over sphere surfaces require high-precision Haversine trigonometric functions. Using NumPy vector broadcasting allows us to evaluate hundreds of vessel trajectories and run 10,000-trial Monte Carlo simulations in milliseconds."*
