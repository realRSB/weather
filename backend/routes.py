from flask import Blueprint, jsonify, request
import requests
from services import geocode_city, fetch_weather, fetch_forecast
from config import WEATHER_API_KEY
from db.supabase_client import get_supabase_client

routes = Blueprint("routes", __name__)

@routes.route("/get_location", methods=["GET"])
def get_location():
    city = request.args.get("city")
    if not city:
        return jsonify({"error": "City is required"}), 400

    try:
        location = geocode_city(city)
        if location:
            return jsonify(location)
        return jsonify({"error": "Location not found"}), 404
    except TimeoutError:
        return jsonify({"error": "Geocoding timed out"}), 504

@routes.route("/weather", methods=["GET"])
def get_weather():
    if not WEATHER_API_KEY:
        return jsonify({"error": "API key is not set"}), 500

    city = request.args.get("city")
    if not city:
        return jsonify({"error": "City is required"}), 400

    try:
        return jsonify(fetch_weather(city))
    except requests.HTTPError:
        return jsonify({"error": "Weather API request failed"}), 502
    except requests.Timeout:
        return jsonify({"error": "Request timed out"}), 504
    except requests.RequestException as e:
        return jsonify({"error": str(e)}), 502

@routes.route("/forecast", methods=["GET"])
def get_forecast():
    if not WEATHER_API_KEY:
        return jsonify({"error": "API key is not set"}), 500

    city = request.args.get("city")
    if not city:
        return jsonify({"error": "City is required"}), 400

    days = request.args.get("days")
    if not days:
        return jsonify({"error": "Days are required"}), 400

    try:
        return jsonify(fetch_forecast(city, days))
    except requests.HTTPError:
        return jsonify({"error": "Weather API request failed"}), 502
    except requests.Timeout:
        return jsonify({"error": "Request timed out"}), 504
    except requests.RequestException as e:
        return jsonify({"error": str(e)}), 502

@routes.route("/save_snapshot", methods=["POST"])
def save_snapshot():
    supabase_client = get_supabase_client()
    if not supabase_client:
        return jsonify({"error": "Supabase client not found"}), 500

    payload = request.get_json()
    required = ["city", "lat", "lng", "snapshot_type", "snapshot"]
    missing = [k for k in required if k not in payload]
    if missing:
        return jsonify({"error": f"Missing fields: {', '.join(missing)}"}), 400

    try:
        row = {
                "city": payload["city"],
                "lat": payload["lat"],
                "lng": payload["lng"],
                "snapshot_type": payload["snapshot_type"],
                "snapshot": payload["snapshot"]
            }
        result = supabase_client.table("snapshots").insert(row).execute()
        return jsonify(result.data), 201
    except Exception as e:
        return jsonify({"error": str(e)}), 400

@routes.route("/get_snapshots", methods=["GET"])
def get_snapshots():
    supabase_client = get_supabase_client()
    if not supabase_client:
        return jsonify({"error": "Supabase client not found"}), 500

    try:
        result = supabase_client.table("snapshots").select("city, lat, lng, created_at").execute()
        return jsonify(result.data), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 400

@routes.route("/clear_snapshots", methods=["DELETE"])
def clear_snapshots():
    supabase_client = get_supabase_client()
    if not supabase_client:
        return jsonify({"error": "Supabase client not found"}), 500

    try:
        result = supabase_client.table("snapshots").delete().neq("id", "00000000-0000-0000-0000-000000000000").execute()
        return jsonify(result.data), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 400