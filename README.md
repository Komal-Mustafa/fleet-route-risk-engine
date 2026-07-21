# FleetPulse — Real-Time Fleet & Logistics Route Risk Engine 🚀

An enterprise-grade **Fleet & Logistics Route Risk Engine** featuring interactive **Leaflet.js dark-mode spatial mapping**, glowing vessel trajectory vectors, vectorized **NumPy** Haversine distance matrices, and 10,000-trial **Monte Carlo ETA Delay Simulations**.

---

## 🌟 Key Features

- **Dynamic Leaflet.js Spatial Map**: Dark-mode cartography tiles (`CartoDB.DarkMatter`) with glowing origin/destination markers and route trajectories across GCC trade hubs (Jebel Ali, Dammam, Riyadh, Jeddah, Salalah, Hamad Port, Shuwaikh).
- **Vectorized Spatial Analytics Core**: Haversine great-circle distance matrix math ($d = R \cdot c$) and route risk indexing.
- **Monte Carlo 10,000-Trial ETA Simulator**: Computes empirical transit time distributions, delay probability percentages, and projected demurrage penalties ($ USD).
- **Electric Cyan Design Palette**: Ultra-sleek dark glassmorphism UI with micro-animations, pulsing radar indicators, and high-density KPI cards.
- **Universal Fleet CSV Uploader**: Drag & drop custom fleet route files (`vessel_id`, `origin_lat`, `origin_lng`, `dest_lat`, `dest_lng`, `speed_knots`, `cargo_value_usd`).

---

## 🚀 Quick Start Guide

### 1. Launch Live Web App (Zero Setup)
```bash
cd fleet-route-risk-engine
python -m http.server 8002
```
Open **`http://localhost:8002`** in your browser!

### 2. Launch FastAPI REST Server
```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8002
```
API Documentation live at `http://localhost:8002/docs`.

### 3. Run Pytest Test Suite
```bash
cmd /c "set PYTHONPATH=backend && python -m pytest backend/tests"
```

---

## 📖 Educational Documentation

For complete Haversine derivations, Monte Carlo math, and client presentation talking points, read **[PROJECT_EXPLAINER.md](file:///C:/Users/Shahab%20Ahmad/.gemini/antigravity/scratch/fleet-route-risk-engine/PROJECT_EXPLAINER.md)**.
