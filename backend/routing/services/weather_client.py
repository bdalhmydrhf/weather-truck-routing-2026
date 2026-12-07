import requests
import time
from datetime import datetime
from typing import Dict, Optional, List

OPEN_METEO_URL = "https://api.open-meteo.com/v1/forecast"

def get_forecast_hourly(lat: float, lon: float, start_date: str, end_date: str) -> Optional[Dict]:
    """single location (used for quick tests)"""
    params = {
        "latitude": lat, "longitude": lon,
        "hourly": "wind_speed_10m,rain,snowfall",
        "wind_speed_unit": "mph", "precipitation_unit": "inch",
        "start_date": start_date, "end_date": end_date, "timezone": "UTC",
    }
    session = requests.Session()
    session.trust_env = False
    try:
        r = session.get(OPEN_METEO_URL, params=params, timeout=30)
        r.raise_for_status()
        return r.json()
    except requests.RequestException:
        return None

def get_weather_at_eta(forecast_data: Dict, eta: datetime) -> Optional[Dict]:
    if not forecast_data or "hourly" not in forecast_data:
        return None
    hourly = forecast_data["hourly"]
    times = hourly.get("time", [])
    if not times:
        return None
    eta_str = eta.strftime("%Y-%m-%dT%H:00")
    if eta_str in times:
        idx = times.index(eta_str)
    else:
        idx = min(range(len(times)), key=lambda i: abs(
            datetime.fromisoformat(times[i]) - eta.replace(tzinfo=None)
        ))
    return {
        "wind_mph": hourly["wind_speed_10m"][idx] or 0.0,
        "rain_in_hr": hourly["rain"][idx] or 0.0,
        "snow_in_hr": hourly["snowfall"][idx] or 0.0,
    }

def get_batch_weather(points: List[Dict], start_date: str, end_date: str) -> List[Optional[Dict]]:
    """
    Fetch weather for many points in parallel using threads.
    points: list of {"lat": ..., "lon": ...}
    Returns list of forecast dicts (or None on failure) in same order.
    """
    from concurrent.futures import ThreadPoolExecutor, as_completed
    
    session = requests.Session()
    session.trust_env = False

    def fetch_one(pt):
        params = {
            "latitude": pt["lat"], "longitude": pt["lon"],
            "hourly": "wind_speed_10m,rain,snowfall",
            "wind_speed_unit": "mph", "precipitation_unit": "inch",
            "start_date": start_date, "end_date": end_date, "timezone": "UTC",
        }
        for attempt in range(2):
            try:
                r = session.get(OPEN_METEO_URL, params=params, timeout=20)
                r.raise_for_status()
                return r.json()
            except requests.RequestException:
                if attempt == 1:
                    return None
                time.sleep(0.5)
        return None

    results = [None] * len(points)
    # max 8 concurrent requests to be polite to the API
    with ThreadPoolExecutor(max_workers=8) as executor:
        futures = {executor.submit(fetch_one, pt): i for i, pt in enumerate(points)}
        for fut in as_completed(futures):
            idx = futures[fut]
            results[idx] = fut.result()
    return results