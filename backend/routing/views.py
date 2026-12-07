from rest_framework.decorators import api_view
from rest_framework.response import Response
from datetime import datetime

from .services.planner import plan_trip
from .services.osrm_client import get_geocode

@api_view(["GET"])
def geocode(request):
    q = request.query_params.get("q", "")
    if not q:
        return Response({"detail": "q parameter required"}, status=400)
    result = get_geocode(q)
    if not result:
        return Response({"detail": "not found"}, status=404)
    return Response(result)

@api_view(["POST"])
def plan(request):
    data = request.data
    required = ["origin", "destination", "departure", "load_lb"]
    for field in required:
        if field not in data:
            return Response({"detail": f"{field} required"}, status=400)
    
    try:
        origin = data["origin"]
        dest = data["destination"]
        origin_tuple = (origin["lon"], origin["lat"]) if isinstance(origin, dict) else tuple(origin)
        dest_tuple = (dest["lon"], dest["lat"]) if isinstance(dest, dict) else tuple(dest)
        
        departure = datetime.fromisoformat(data["departure"].replace("Z", "+00:00"))
        load_lb = float(data["load_lb"])
        interval = int(data.get("interval_miles", 25))
        
        result = plan_trip(origin_tuple, dest_tuple, departure, load_lb, interval)
        
        if "error" in result:
            return Response(result, status=422)
        return Response(result)
    except Exception as e:
        return Response({"detail": str(e)}, status=500)

@api_view(["GET"])
def health(request):
    return Response({"status": "ok"})
