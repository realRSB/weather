from flask import Blueprint, jsonify, request
import requests
from services import geocode_city, fetch_weather, fetch_forecast
from config import WEATHER_API_KEY
from db import db
from models import Snapshot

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
    payload = request.get_json(silent=True) or {}
    required = ["city", "lat", "lng", "snapshot_type", "snapshot"]
    missing = [k for k in required if k not in payload]
    if missing:
        return jsonify({"error": f"Missing fields: {', '.join(missing)}"}), 400

    new_snapshot = Snapshot(
        city=payload["city"],
        lat=payload["lat"],
        lng=payload["lng"],
        snapshot_type=payload["snapshot_type"],
        snapshot=payload["snapshot"]
    )
    db.session.add(new_snapshot)
    db.session.commit()
    return jsonify(new_snapshot.to_json()), 201

@routes.route("/get_snapshots", methods=["GET"])
def get_snapshots():
    snapshots = Snapshot.query.order_by(Snapshot.created_at.desc()).all()
    return jsonify([snapshot.to_json() for snapshot in snapshots]), 200 

@routes.route("/clear_snapshots", methods=["DELETE"])
def clear_snapshots():
    Snapshot.query.delete()
    db.session.commit()
    return jsonify({"message": "All snapshots cleared"}), 200