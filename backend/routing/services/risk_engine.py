# routing/services/risk_engine.py
from typing import Dict, Any

SEVERITY_ORDER = {
    "Low": 0,
    "Moderate": 1,
    "High": 2,
    "Severe": 3,
    "No Travel": 4,
}

def classify_wind(wind_mph: float) -> str:
    if wind_mph < 25:
        return "Low"
    if wind_mph <= 34:
        return "Moderate"
    if wind_mph <= 44:
        return "High"
    if wind_mph <= 54:
        return "Severe"
    return "No Travel"

def classify_rain(rain_in_hr: float) -> str:
    if rain_in_hr < 0.10:
        return "Low"
    if rain_in_hr <= 0.25:
        return "Moderate"
    if rain_in_hr <= 0.50:
        return "High"
    if rain_in_hr <= 1.00:
        return "Severe"
    return "No Travel"

def classify_snow(snow_in_hr: float) -> str:
    if snow_in_hr < 0.5:
        return "Low"
    if snow_in_hr <= 1.0:
        return "Moderate"
    if snow_in_hr <= 2.0:
        return "High"
    if snow_in_hr <= 3.0:
        return "Severe"
    return "No Travel"

def combine_weather_risk(wind_class: str, rain_class: str, snow_class: str) -> str:
    return max([wind_class, rain_class, snow_class], key=lambda x: SEVERITY_ORDER[x])

def apply_load_rules(wind_mph: float, load_lb: float, base_class: str) -> str:
    """
    Load rules من المتطلبات:
    - ≥55 mph → No Travel لأي حمولة
    - 45–54 mph + >30,000 lb → No Travel
    - 35–44 mph + >40,000 lb → Severe
    """
    if wind_mph >= 55:
        return "No Travel"
    if 45 <= wind_mph <= 54 and load_lb > 30000:
        return "No Travel"
    if 35 <= wind_mph <= 44 and load_lb > 40000:
        # لا تخفض مستوى الخطر أبداً؛ إذا كان base_class أعلى من Severe، اتركيه كما هو
        if SEVERITY_ORDER[base_class] < SEVERITY_ORDER["Severe"]:
            return "Severe"
    return base_class

def assess_checkpoint(wind_mph: float, rain_in_hr: float, snow_in_hr: float, load_lb: float) -> Dict[str, Any]:
    """
    يرجع dict فيه التصنيف النهائي + تفاصيل كل عامل.
    """
    wind_class = classify_wind(wind_mph)
    rain_class = classify_rain(rain_in_hr)
    snow_class = classify_snow(snow_in_hr)
    
    weather_combined = combine_weather_risk(wind_class, rain_class, snow_class)
    final_class = apply_load_rules(wind_mph, load_lb, weather_combined)
    
    # تحديد العامل اللي حدد التصنيف (للعرض في الواجهة)
    if final_class == "No Travel" and wind_mph >= 55:
        reason = "wind >= 55 mph"
    elif final_class == "No Travel" and 45 <= wind_mph <= 54 and load_lb > 30000:
        reason = "heavy load in high wind"
    elif final_class == "Severe" and 35 <= wind_mph <= 44 and load_lb > 40000:
        reason = "heavy load in severe wind"
    else:
        max_level = max(SEVERITY_ORDER[wind_class], SEVERITY_ORDER[rain_class], SEVERITY_ORDER[snow_class])
        if SEVERITY_ORDER[wind_class] == max_level:
            reason = f"wind ({wind_mph:.1f} mph)"
        elif SEVERITY_ORDER[rain_class] == max_level:
            reason = f"rain ({rain_in_hr:.2f} in/hr)"
        else:
            reason = f"snow ({snow_in_hr:.2f} in/hr)"
    
    return {
        "risk_level": final_class,
        "wind_class": wind_class,
        "rain_class": rain_class,
        "snow_class": snow_class,
        "reason": reason,
        "wind_mph": round(wind_mph, 1),
        "rain_in_hr": round(rain_in_hr, 3),
        "snow_in_hr": round(snow_in_hr, 2),
    }