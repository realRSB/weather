from geopy.geocoders import Nominatim
import requests
from config import BASE_URL, REQUEST_TIMEOUT, WEATHER_API_KEY

def geocode_city(city: str):
    geolocator = Nominatim(user_agent="weather", timeout=REQUEST_TIMEOUT)
    location = geolocator.geocode(city)
    if not location:
        return None
    return {
        "address": location.address,
        "lat": location.latitude,
        "lng": location.longitude,
    }

def fetch_weather(city: str):
    if not WEATHER_API_KEY:
        return None
    params = {"key": WEATHER_API_KEY, "q": city}
    url = f"{BASE_URL}/current.json"
    resp = requests.get(url, params=params, timeout=REQUEST_TIMEOUT)
    resp.raise_for_status()
    return resp.json()

def fetch_forecast(city: str, days: str):
    if not WEATHER_API_KEY:
        return None
    params = {"key": WEATHER_API_KEY, "q": city, "days": days}
    url = f"{BASE_URL}/forecast.json"
    resp = requests.get(url, params=params, timeout=REQUEST_TIMEOUT)
    resp.raise_for_status()
    return resp.json()
