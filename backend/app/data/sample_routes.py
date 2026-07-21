"""
Sample GCC Trade Lanes & Maritime Logistics Fleet Data.
"""

from typing import List, Dict, Any

SAMPLE_FLEET_ROUTES: List[Dict[str, Any]] = [
    {
        "vessel_id": "VESSEL-DXB-01",
        "vessel_name": "Jebel Ali Express IV",
        "cargo_type": "Electronics & Consumer Goods",
        "origin_name": "Jebel Ali Port (Dubai)",
        "origin_lat": 24.9857,
        "origin_lng": 55.0683,
        "dest_name": "King Abdulaziz Port (Dammam)",
        "dest_lat": 26.5400,
        "dest_lng": 50.1500,
        "speed_knots": 18.5,
        "weather_severity": 0.15,
        "port_congestion_index": 0.20,
        "cargo_value_usd": 2800000.0
    },
    {
        "vessel_id": "VESSEL-RUH-09",
        "vessel_name": "Desert Overland Convoy 40",
        "cargo_type": "Automotive Engine Parts",
        "origin_name": "King Abdulaziz Port (Dammam)",
        "origin_lat": 26.5400,
        "origin_lng": 50.1500,
        "dest_name": "Riyadh Dry Port Hub",
        "dest_lat": 24.6467,
        "dest_lng": 46.7583,
        "speed_knots": 22.0,
        "weather_severity": 0.45,  # Desert sandstorm risk
        "port_congestion_index": 0.35,
        "cargo_value_usd": 1400000.0
    },
    {
        "vessel_id": "VESSEL-JED-03",
        "vessel_name": "Red Sea Pioneer",
        "cargo_type": "Pharmaceutical Cold Chain",
        "origin_name": "Jeddah Islamic Port",
        "origin_lat": 21.4683,
        "origin_lng": 39.1633,
        "dest_name": "King Abdullah Port (KAEC)",
        "dest_lat": 22.5283,
        "dest_lng": 39.1083,
        "speed_knots": 16.0,
        "weather_severity": 0.65,  # High wave swells
        "port_congestion_index": 0.55,
        "cargo_value_usd": 4200000.0
    },
    {
        "vessel_id": "VESSEL-OMN-12",
        "vessel_name": "Salalah Trans-Ocean Voyager",
        "cargo_type": "Industrial Solar Modules",
        "origin_name": "Port of Salalah (Oman)",
        "origin_lat": 16.9383,
        "origin_lng": 54.0050,
        "dest_name": "Hamad Port (Qatar)",
        "dest_lat": 25.0117,
        "dest_lng": 51.6117,
        "speed_knots": 14.5,
        "weather_severity": 0.25,
        "port_congestion_index": 0.30,
        "cargo_value_usd": 3100000.0
    },
    {
        "vessel_id": "VESSEL-KWT-88",
        "vessel_name": "Shuwaikh Cargo Liner",
        "cargo_type": "FMCG Food & Produce",
        "origin_name": "Khalifa Port (Abu Dhabi)",
        "origin_lat": 24.8083,
        "origin_lng": 54.6600,
        "dest_name": "Shuwaikh Port (Kuwait)",
        "dest_lat": 29.3517,
        "dest_lng": 47.9333,
        "speed_knots": 17.0,
        "weather_severity": 0.10,
        "port_congestion_index": 0.80,  # High port anchorage queue
        "cargo_value_usd": 950000.0
    }
]
