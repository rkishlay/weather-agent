from langchain_core.tools import tool
import httpx
from datetime import datetime

# WMO Weather Codes interpretation
WMO_CODES = {
    0: "Clear sky",
    1: "Mainly clear", 2: "Partly cloudy", 3: "Overcast",
    45: "Fog", 48: "Depositing rime fog",
    51: "Drizzle: Light", 53: "Drizzle: Moderate", 55: "Drizzle: Dense",
    56: "Freezing Drizzle: Light", 57: "Freezing Drizzle: Dense",
    61: "Rain: Slight", 63: "Rain: Moderate", 65: "Rain: Heavy",
    66: "Freezing Rain: Light", 67: "Freezing Rain: Heavy",
    71: "Snow fall: Slight", 73: "Snow fall: Moderate", 75: "Snow fall: Heavy",
    77: "Snow grains",
    80: "Rain showers: Slight", 81: "Rain showers: Moderate", 82: "Rain showers: Violent",
    85: "Snow showers: Slight", 86: "Snow showers: Heavy",
    95: "Thunderstorm: Slight or moderate",
    96: "Thunderstorm with slight hail", 99: "Thunderstorm with heavy hail"
}

def get_lat_lon(city_name: str) -> tuple[float, float, str] | None:
    """
    Fetches latitude, longitude, and formatted name for a given city using Open-Meteo Geocoding API.
    """
    try:
        url = f"https://geocoding-api.open-meteo.com/v1/search?name={city_name}&count=1&language=en&format=json"
        with httpx.Client() as client:
            resp = client.get(url)
            resp.raise_for_status()
            data = resp.json()
            
        if not data.get("results"):
            return None
            
        result = data["results"][0]
        return result["latitude"], result["longitude"], f"{result['name']}, {result.get('country', '')}"
    except Exception as e:
        print(f"Error fetching geocoding data: {e}")
        return None

def fetch_weather_data(lat: float, lon: float) -> dict | None:
    """
    Fetches current weather data from Open-Meteo API.
    """
    try:
        url = "https://api.open-meteo.com/v1/forecast"
        params = {
            "latitude": lat,
            "longitude": lon,
            "current_weather": "true",
            "timezone": "auto"
        }
        with httpx.Client() as client:
            resp = client.get(url, params=params)
            resp.raise_for_status()
            return resp.json().get("current_weather")
    except Exception as e:
        print(f"Error fetching weather data: {e}")
        return None

@tool
def get_weather(city: str) -> str:
    """
    Get the current weather for a specific city. 
    Returns temperature, wind speed, weather condition, day/night status, and time.
    """
    
    # 1. Geocode
    location = get_lat_lon(city)
    if not location:
        return f"Could not find coordinates for city: {city}"
    
    lat, lon, place_name = location
    
    # 2. Fetch Weather
    weather = fetch_weather_data(lat, lon)
    if not weather:
        return f"Could not fetch weather data for {place_name}."
    
    # 3. Parse and Format
    temp = weather.get("temperature")
    wind_speed = weather.get("windspeed")
    wind_dir = weather.get("winddirection")
    is_day = weather.get("is_day")
    weather_code = weather.get("weathercode")
    time_str = weather.get("time") # ISO 8601
    
    condition = WMO_CODES.get(weather_code, f"Unknown code ({weather_code})")
    day_night = "Day" if is_day == 1 else "Night"
    
    return (
        f"Weather in {place_name}:\n"
        f"- Condition: {condition}\n"
        f"- Temperature: {temp}°C\n"
        f"- Wind: {wind_speed} km/h (Direction: {wind_dir}°)\n"
        f"- Status: {day_night}\n"
        f"- Observation Time: {time_str}"
    )
