import requests
import os
from typing import List, Dict, Optional

# OSRM demo server (public, rate-limited: max 1 req/sec)
OSRM_BASE = "https://router.project-osrm.org/route/v1"

def get_routes(origin: tuple, destination: tuple, api_key: str = None) -> Optional[List[Dict]]:
    """
    origin/destination: (lon, lat)
    OSRM expects: lon,lat;lon,lat
    Returns list of routes with distance, duration, geometry.
    Requests alternatives=true to get up to 3 routes.
    """
    coords = f"{origin[0]},{origin[1]};{destination[0]},{destination[1]}"
    url = f"{OSRM_BASE}/driving/{coords}"
    params = {
        "alternatives": "3",
        "geometries": "geojson",
        "overview": "full",
        "steps": "false",
    }
    
    session = requests.Session()
    session.trust_env = False
    
    try:
        resp = session.get(url, params=params, timeout=30)
        resp.raise_for_status()
        data = resp.json()
        
        if data.get("code") != "Ok":
            print(f"OSRM error: {data.get('code')}")
            return None
        
        routes = data.get("routes", [])
        if not routes:
            return None
        
        results = []
        for r in routes:
            results.append({
                "distance_m": r.get("distance", 0),
                "duration_s": r.get("duration", 0),
                "geometry": r.get("geometry"),
            })
        return results
    except requests.RequestException as e:
        print(f"OSRM connection error: {e}")
        return None

def get_geocode(query: str, api_key: str = None) -> Optional[Dict]:
    """
    Geocoding using OpenCage API (reliable, global coverage).
    """
    api_key = api_key or os.getenv("OPENCAGE_API_KEY")
    if not api_key:
        print("Warning: OPENCAGE_API_KEY not set.")
        return None

    url = "https://api.opencagedata.com/geocode/v1/json"
    params = {
        "q": query,
        "key": api_key,
        "limit": 1,
        "no_annotations": 1,
    }

    session = requests.Session()
    session.trust_env = False

    try:
        resp = session.get(url, params=params, timeout=10)
        resp.raise_for_status()
        data = resp.json()
        if data.get("results"):
            f = data["results"][0]
            return {
                "label": f["formatted"],
                "lon": f["geometry"]["lng"],
                "lat": f["geometry"]["lat"],
            }
    except requests.RequestException as e:
        print(f"OpenCage error: {e}")
    
    return None