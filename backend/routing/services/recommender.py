def recommend_route(routes: list) -> tuple:
    """
    الترتيب الإلزامي حسب المتطلبات:
    1. Fewest Severe miles
    2. Fewest High miles
    3. Lowest average risk
    4. Shortest travel time
    """
    def sort_key(r):
        return (
            r["severe_miles"],
            r["high_miles"],
            r["avg_risk_score"],
            r["duration_hours"],
        )
    
    sorted_routes = sorted(routes, key=sort_key)
    
    return 0, sorted_routes