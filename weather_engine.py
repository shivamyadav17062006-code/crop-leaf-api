import requests

def get_weather(lat: float, lon: float):
    """
    Fetches real-time weather from Open-Meteo.
    """
    try:
        url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current=temperature_2m,relative_humidity_2m,precipitation"
        response = requests.get(url, timeout=5)
        response.raise_for_status()
        data = response.json()
        current = data.get("current", {})
        
        return {
            "temp": current.get("temperature_2m", 25),
            "humidity": current.get("relative_humidity_2m", 50),
            "rainfall": current.get("precipitation", 0)
        }
    except Exception as e:
        print(f"Weather API error: {e}")
        # Default fallback values
        return {"temp": 25, "humidity": 50, "rainfall": 0}

def calculate_weather_risk(temp: float, humidity: float, rainfall: float):
    """
    Calculates disease risk based on weather parameters.
    """
    if humidity > 80 and temp > 25 and rainfall > 50:
        return "High", 0.9
    elif humidity > 60:
        return "Medium", 0.6
    else:
        return "Low", 0.2

def calculate_severity_score(leaf_infection_pct: float, spread_rate_days: float, weather_risk_score: float):
    """
    Calculates overall severity score (0-100).
    Severity Score = (Leaf Infection * 0.5) + (Spread Rate * 0.3) + (Weather Risk * 0.2)
    Spread Rate factor: Lower spread days means faster spread, so we invert or cap it.
    Let's define Spread Rate Factor: 100 if < 2 days, 50 if 3-7 days, 10 if > 7 days.
    """
    infection_factor = min(100, max(0, leaf_infection_pct))
    
    if spread_rate_days <= 2:
        spread_factor = 100
    elif spread_rate_days <= 7:
        spread_factor = 50
    else:
        spread_factor = 10

    weather_factor = weather_risk_score * 100

    severity_score = (infection_factor * 0.5) + (spread_factor * 0.3) + (weather_factor * 0.2)
    severity_score = min(100, max(0, severity_score))

    if severity_score <= 30:
        category = "Mild"
        color = "low"
    elif severity_score <= 70:
        category = "Moderate"
        color = "medium"
    else:
        category = "Severe"
        color = "high"
        
    return int(severity_score), category, color
