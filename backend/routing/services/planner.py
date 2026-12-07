from datetime import datetime, timedelta
from typing import List, Dict
import math

from .osrm_client import get_routes
from .weather_client import get_batch_weather, get_weather_at_eta
from .risk_engine import assess_checkpoint
from .recommender import recommend_route

MILES_TO_METERS = 1609.34

def haversine_miles(lat1, lon1, lat2, lon2):
    R = 3958.8
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = math.sin(dlat/2)**2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon/2)**2
    return R * 2 * math.asin(math.sqrt(a))

def interpolate_point(coords, target_miles, total_miles):
    if total_miles <= 0:
        return coords[0]
    cum = 0
    for i in range(len(coords) - 1):
        lon1, lat1 = coords[i][0], coords[i][1]
        lon2, lat2 = coords[i+1][0], coords[i+1][1]
        seg_miles = haversine_miles(lat1, lon1, lat2, lon2)
        if cum + seg_miles >= target_miles:
            t = (target_miles - cum) / seg_miles if seg_miles > 0 else 0
            return [lon1 + t*(lon2-lon1), lat1 + t*(lat2-lat1)]
        cum += seg_miles
    return coords[-1]

def plan_trip(origin, destination, departure: datetime, load_lb: float, interval_miles: int = 25) -> Dict:
    routes = get_routes(origin, destination)
    if not routes:
        return {"error": "No routes found"}
    
    routes = routes[:3]
    start_date = departure.strftime("%Y-%m-%d")
    end_date = (departure + timedelta(days=2)).strftime("%Y-%m-%d")
    
    all_checkpoints = []
    route_meta = []

    for r_idx, route in enumerate(routes):
        geom = route["geometry"]["coordinates"]
        total_miles = route["distance_m"] / MILES_TO_METERS
        total_hours = route["duration_s"] / 3600
        route_meta.append({
            "distance_miles": round(total_miles, 1),
            "duration_hours": round(total_hours, 2),
            "geometry": geom,
            "total_miles": total_miles,
            "total_hours": total_hours,
        })
        checkpoints = []
        dist = 0
        while dist <= total_miles:
            point = interpolate_point(geom, dist, total_miles)
            eta = departure + timedelta(hours=(dist / total_miles) * total_hours) if total_miles > 0 else departure
            cp = {
                "distance_miles": round(dist, 1),
                "lon": point[0],
                "lat": point[1],
                "eta": eta.isoformat(),
            }
            checkpoints.append(cp)
            all_checkpoints.append((r_idx, cp))
            dist += interval_miles
        if checkpoints[-1]["distance_miles"] < total_miles:
            cp = {
                "distance_miles": round(total_miles, 1),
                "lon": geom[-1][0],
                "lat": geom[-1][1],
                "eta": (departure + timedelta(hours=total_hours)).isoformat(),
            }
            checkpoints.append(cp)
            all_checkpoints.append((r_idx, cp))
        route_meta[r_idx]["checkpoints"] = checkpoints

    points = [{"lat": cp["lat"], "lon": cp["lon"]} for _, cp in all_checkpoints]
    forecasts = get_batch_weather(points, start_date, end_date)

    for (r_idx, cp), forecast in zip(all_checkpoints, forecasts):
        eta_dt = datetime.fromisoformat(cp["eta"])
        weather = get_weather_at_eta(forecast, eta_dt) if forecast else None
        if weather:
            risk = assess_checkpoint(weather["wind_mph"], weather["rain_in_hr"], weather["snow_in_hr"], load_lb)
            cp.update(risk)
        else:
            cp.update({
                "risk_level": "No data", "reason": "forecast unavailable",
                "wind_mph": None, "rain_in_hr": None, "snow_in_hr": None,
            })

    all_route_data = []
    for r_idx, meta in enumerate(route_meta):
        checkpoints = meta["checkpoints"]
        mile_by_level = {k: 0.0 for k in ["Low", "Moderate", "High", "Severe", "No Travel", "No data"]}
        for i, cp in enumerate(checkpoints):
            if i < len(checkpoints) - 1:
                seg = checkpoints[i+1]["distance_miles"] - cp["distance_miles"]
                mile_by_level[cp["risk_level"]] += seg
        risk_score_map = {"Low": 0, "Moderate": 1, "High": 2, "Severe": 3, "No Travel": 4}
        total_known = sum(v for k, v in mile_by_level.items() if k != "No data")
        if total_known > 0:
            avg_risk = sum(v * risk_score_map.get(k, 0) for k, v in mile_by_level.items() if k != "No data") / total_known
        else:
            avg_risk = 0
        all_route_data.append({
            "distance_miles": meta["distance_miles"],
            "duration_hours": meta["duration_hours"],
            "geometry": meta["geometry"],
            "checkpoints": checkpoints,
            "mile_by_level": {k: round(v, 1) for k, v in mile_by_level.items()},
            "avg_risk_score": round(avg_risk, 2),
            "severe_miles": round(mile_by_level.get("Severe", 0), 1),
            "high_miles": round(mile_by_level.get("High", 0), 1),
        })

    recommended_idx, sorted_routes = recommend_route(all_route_data)
    return {
        "routes": sorted_routes,
        "recommended_index": recommended_idx,
        "departure": departure.isoformat(),
        "load_lb": load_lb,
    }