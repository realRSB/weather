import requests

def fetch_location(backend_url: str, city_name: str, timeout: int):
    r = requests.get(f"{backend_url}/get_location", params={"city": city_name}, timeout=timeout)
    r.raise_for_status()
    return r.json()

def fetch_weather(backend_url: str, city_name: str, timeout: int):
    r = requests.get(f"{backend_url}/weather", params={"city": city_name}, timeout=timeout)
    r.raise_for_status()
    return r.json()

def fetch_forecast(backend_url: str, city_name: str, days: int, timeout: int):
    r = requests.get(
        f"{backend_url}/forecast",
        params={"city": city_name, "days": days},
        timeout=timeout,
    )
    r.raise_for_status()
    return r.json()

def save_snapshot(backend_url: str, payload: dict, timeout: int):
    r = requests.post(f"{backend_url}/save_snapshot", json=payload, timeout=timeout)
    r.raise_for_status()
    return r.json()

def get_snapshots(backend_url: str, timeout: int):
    r = requests.get(f"{backend_url}/get_snapshots", timeout=timeout)
    r.raise_for_status()
    return r.json()

def clear_snapshots(backend_url: str, timeout: int):
    r = requests.delete(f"{backend_url}/clear_snapshots", timeout=timeout)
    r.raise_for_status()
    return r.json()