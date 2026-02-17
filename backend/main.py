from flask import Flask, request, jsonify
from dotenv import load_dotenv
import requests
import os
from geopy.geocoders import Nominatim
from supabase import create_client

load_dotenv()
WEATHER_API_KEY = os.getenv("WEATHER_API_KEY")
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_SERVICE_ROLE_KEY = os.getenv("SUPABASE_SERVICE_ROLE_KEY")

BASE_URL = "https://api.weatherapi.com/v1"
REQUEST_TIMEOUT = 10

app = Flask(__name__)

def get_supabase_client():
    if not SUPABASE_URL or not SUPABASE_SERVICE_ROLE_KEY:
        return None
    return create_client(SUPABASE_URL, SUPABASE_SERVICE_ROLE_KEY)

def get_bearer_token():
    auth_header = request.headers.get("Authorization", "")
    if not auth_header.startswith("Bearer "):
        return None
    return auth_header.removeprefix("Bearer ").strip()

def get_user_id_from_token(supabase_client, access_token):
    try:
        user_resp = supabase_client.auth.get_user(access_token)
        return user_resp.user.id if user_resp and user_resp.user else None
    except Exception:
        return None

@app.route("/get_location", methods=["GET"])
def get_location():
    geolocator = Nominatim(user_agent="weather", timeout=REQUEST_TIMEOUT)

    city = request.args.get("city")
    if not city:
        return jsonify({"error": "City is required"}), 400

    try:
        location = geolocator.geocode(city)
        if location:
            return jsonify({
                "address": location.address,
                "lat": location.latitude,
                "lng": location.longitude
            })
        return jsonify({"error": "Location not found"}), 404
    except TimeoutError:
        return jsonify({"error": "Geocoding timed out"}), 504

@app.route("/weather", methods=["GET"])
def get_weather():
    if not WEATHER_API_KEY:
        return jsonify({"error": "API key is not set"}), 500

    city = request.args.get("city")
    if not city:
        return jsonify({"error": "City is required"}), 400

    params = {"key": WEATHER_API_KEY, "q": city}
    url = f"{BASE_URL}/current.json"

    try:
        resp = requests.get(url, params=params, timeout=REQUEST_TIMEOUT)
        resp.raise_for_status()
        return jsonify(resp.json())
    except requests.HTTPError:
        try:
            return jsonify(resp.json()), resp.status_code
        except Exception:
            return jsonify({"error": "Weather API request failed"}), 502
    except requests.Timeout:
        return jsonify({"error": "Request timed out"}), 504
    except requests.RequestException as e:
        return jsonify({"error": str(e)}), 502

@app.route("/forecast", methods=["GET"])
def get_forecast():
    if not WEATHER_API_KEY:
        return jsonify({"error": "API key is not set"}), 500

    city = request.args.get("city")
    if not city:
        return jsonify({"error": "City is required"}), 400

    days = request.args.get("days")
    if not days:
        return jsonify({"error": "Days are required"}), 400

    params = {"key": WEATHER_API_KEY, "q": city, "days": days}
    url = f"{BASE_URL}/forecast.json"

    try:
        resp = requests.get(url, params=params, timeout=REQUEST_TIMEOUT)
        resp.raise_for_status()
        return jsonify(resp.json())
    except requests.HTTPError:
        try:
            return jsonify(resp.json()), resp.status_code
        except Exception:
            return jsonify({"error": "Weather API request failed"}), 502
    except requests.Timeout:
        return jsonify({"error": "Request timed out"}), 504
    except requests.RequestException as e:
        return jsonify({"error": str(e)}), 502

@app.route("/save_snapshot", methods=["POST"])
def save_snapshot():
    supabase_client = get_supabase_client()
    if not supabase_client:
        return jsonify({"error": "Supabase is not configured"}), 500

    access_token = get_bearer_token()
    if not access_token:
        return jsonify({"error": "Missing bearer token"}), 401

    user_id = get_user_id_from_token(supabase_client, access_token)
    if not user_id:
        return jsonify({"error": "Invalid or expired token"}), 401

    payload = request.get_json(silent=True) or {}
    city = payload.get("city")
    lat = payload.get("lat")
    lng = payload.get("lng")
    snapshot_type = payload.get("snapshot_type")
    snapshot = payload.get("snapshot")

    missing = [key for key in ("city", "lat", "lng", "snapshot_type", "snapshot") if payload.get(key) is None]
    if missing:
        return jsonify({"error": f"Missing fields: {', '.join(missing)}"}), 400

    if snapshot_type not in ("weather", "forecast"):
        return jsonify({"error": "snapshot_type must be 'weather' or 'forecast'"}), 400

    record = {
        "user_id": user_id,
        "city": city,
        "lat": lat,
        "lng": lng,
        "snapshot_type": snapshot_type,
        "snapshot": snapshot,
    }

    try:
        result = supabase_client.table("weather_snapshots").insert(record).execute()
        inserted = result.data[0] if result and result.data else None
        return jsonify({"status": "ok", "id": inserted.get("id") if inserted else None}), 201
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
