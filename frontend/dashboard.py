import streamlit as st
st.set_page_config(page_title="Weather Dashboard", page_icon=":sunny:", initial_sidebar_state="expanded")

from streamlit_globe import streamlit_globe
import requests
import os
from supabase import create_client

BACKEND_URL = "http://127.0.0.1:5000"
REQUEST_TIMEOUT = 10
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_ANON_KEY = os.getenv("SUPABASE_ANON_KEY")

def get_supabase_client():
    if not SUPABASE_URL or not SUPABASE_ANON_KEY:
        return None
    return create_client(SUPABASE_URL, SUPABASE_ANON_KEY)

def get_location(city_name):
    r = requests.get(f"{BACKEND_URL}/get_location", params={"city": city_name}, timeout=REQUEST_TIMEOUT)
    r.raise_for_status()
    data = r.json()
    st.write("latitude:", data["lat"], "longitude:", data["lng"]) 

    pointsData=[{'lat': data['lat'], 'lng': data['lng'], 'size': 0.3, 'color': 'red'}]
    labelsData=[{'lat': data['lat'], 'lng': data['lng'], 'size': 0.3, 'color': 'red', 'text': city_name}]
    streamlit_globe(pointsData=pointsData, labelsData=labelsData, daytime='day', width=800, height=600)
    return data["lat"], data["lng"]

def save_snapshot(access_token, city, lat, lng, snapshot_type, snapshot):
    if not access_token:
        st.info("Sign in to save snapshots.")
        return

    payload = {
        "city": city,
        "lat": lat,
        "lng": lng,
        "snapshot_type": snapshot_type,
        "snapshot": snapshot,
    }
    headers = {"Authorization": f"Bearer {access_token}"}
    r = requests.post(f"{BACKEND_URL}/save_snapshot", json=payload, headers=headers, timeout=REQUEST_TIMEOUT)
    if r.status_code not in (200, 201):
        st.warning(f"Save failed: {r.text}")

def display_results(type, data):

    if type == "weather":
        current = data.get("current", {})

        st.subheader("Current Weather")
        st.write(f"Temperature: {current.get('temp_f', 'N/A')}°F")
        st.write(f"Condition: {current.get('condition', {}).get('text', 'N/A')}")
        st.write(f"Humidity: {current.get('humidity', 'N/A')}%")
        st.write(f"Wind Speed: {current.get('wind_mph', 'N/A')} mph")
        st.write(f"Pressure: {current.get('pressure_mb', 'N/A')} mb")
        st.write(f"Visibility: {current.get('vis_km', 'N/A')} km")
        st.write(f"Last Updated: {current.get('last_updated', 'N/A')}")

    elif type == "forecast":
        forecast_days = data.get("forecast", {}).get("forecastday", [])

        if not forecast_days:
            st.write("No forecast data available.")
            return

        for day_data in forecast_days[:3]:
            day = day_data.get("day", {})
            date = day_data.get("date", "Unknown Date")

            st.subheader(f"Forecast for {date}")
            st.write(f"Max Temp: {day.get('maxtemp_f', 'N/A')}°F")
            st.write(f"Min Temp: {day.get('mintemp_f', 'N/A')}°F")
            st.write(f"Condition: {day.get('condition', {}).get('text', 'N/A')}")
            st.write(f"Avg Humidity: {day.get('avghumidity', 'N/A')}%")
            st.write(f"Max Wind: {day.get('maxwind_mph', 'N/A')} mph")
            st.write("---")


st.title("Weather API Playground")

supabase = get_supabase_client()
if "access_token" not in st.session_state:
    st.session_state.access_token = None
if "user_email" not in st.session_state:
    st.session_state.user_email = None

with st.sidebar:
    st.sidebar.title("Settings")
    if not supabase:
        st.sidebar.error("Supabase is not configured. Set SUPABASE_URL and SUPABASE_ANON_KEY.")
    else:
        if not st.session_state.access_token:
            with st.form("auth_form"):
                st.subheader("Sign in")
                email = st.text_input("Email")
                password = st.text_input("Password", type="password")
                login = st.form_submit_button("Sign in")
                signup = st.form_submit_button("Sign up")

            if login:
                try:
                    auth = supabase.auth.sign_in_with_password({"email": email, "password": password})
                    st.session_state.access_token = auth.session.access_token
                    st.session_state.user_email = auth.user.email
                    st.sidebar.success("Signed in.")
                except Exception as e:
                    st.sidebar.error(f"Sign in failed: {e}")

            if signup:
                try:
                    auth = supabase.auth.sign_up({"email": email, "password": password})
                    if auth.session:
                        st.session_state.access_token = auth.session.access_token
                        st.session_state.user_email = auth.user.email
                        st.sidebar.success("Signed up and signed in.")
                    else:
                        st.sidebar.info("Check your email to confirm your account.")
                except Exception as e:
                    st.sidebar.error(f"Sign up failed: {e}")
        else:
            st.sidebar.write(f"Signed in as {st.session_state.user_email}")
            if st.sidebar.button("Sign out"):
                try:
                    supabase.auth.sign_out()
                except Exception:
                    pass
                st.session_state.access_token = None
                st.session_state.user_email = None

    with st.form("weather_form"):
        city = st.text_input("Enter a city", "New York")
        selected_option = st.radio("Select an option", ["Weather", "Forecast"])
        days = 3
        if selected_option == "Forecast":
            days = st.slider("Select the number of days", min_value=1, max_value=14, value=3)
        submit_label = "Get Weather" if selected_option == "Weather" else "Get Forecast"
        submitted = st.form_submit_button(submit_label)

if submitted and selected_option == "Weather":
    try:
        r = requests.get(f"{BACKEND_URL}/weather", params={"city": city}, timeout=REQUEST_TIMEOUT)
        r.raise_for_status()
        data = r.json()

        st.subheader(f"Weather in {city}")
        lat, lng = get_location(city)
        display_results(type="weather", data=data)
        save_snapshot(st.session_state.access_token, city, lat, lng, "weather", data)

        # st.json(data)

    except requests.HTTPError:
        st.error(f"Backend error: {r.text}")
    except requests.RequestException as e:
        st.error(f"Request failed: {e}")

if submitted and selected_option == "Forecast":
    try:
        r = requests.get(f"{BACKEND_URL}/forecast", params={"city": city, "days": days}, timeout=REQUEST_TIMEOUT)
        r.raise_for_status()
        data = r.json()

        st.subheader(f"Forecast for {city}")
        lat, lng = get_location(city)
        display_results(type="forecast", data=data)
        save_snapshot(st.session_state.access_token, city, lat, lng, "forecast", data)

    except requests.HTTPError:
        st.error(f"Backend error: {r.text}")
    except requests.RequestException as e:
        st.error(f"Request failed: {e}")
