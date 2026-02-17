import streamlit as st
st.set_page_config(page_title="Weather Dashboard", page_icon=":sunny:", initial_sidebar_state="expanded")

import requests
from routes import render_location_globe, render_weather_results, render_forecast_results
from services import fetch_location, fetch_weather, fetch_forecast, save_snapshot

BACKEND_URL = "http://127.0.0.1:5000"
REQUEST_TIMEOUT = 10

def handle_submission(selected_option, city, days):
    try:
        if selected_option == "Weather":
            data = fetch_weather(BACKEND_URL, city, REQUEST_TIMEOUT)
            title = f"Weather in {city}"
        else:
            data = fetch_forecast(BACKEND_URL, city, days, REQUEST_TIMEOUT)
            title = f"Forecast for {city}"

        st.subheader(title)
        location = fetch_location(BACKEND_URL, city, REQUEST_TIMEOUT)
        render_location_globe(location, city)

        if selected_option == "Weather":
            render_weather_results(data)
            payload = {
                "city": city,
                "lat": location.get("lat"),
                "lng": location.get("lng"),
                "snapshot_type": "weather",
                "snapshot": data,
            }
            save_snapshot(BACKEND_URL, payload, REQUEST_TIMEOUT)
            
        else:
            render_forecast_results(data)
            payload = {
                "city": city,
                "lat": location.get("lat"),
                "lng": location.get("lng"),
                "snapshot_type": "forecast",
                "snapshot": data,
            }
            save_snapshot(BACKEND_URL, payload, REQUEST_TIMEOUT)

        # st.json(data)
    except requests.HTTPError as e:
        if e.response is not None:
            st.error(f"Backend error: {e.response.text}")
        else:
            st.error("Backend error.")
    except requests.RequestException as e:
        st.error(f"Request failed: {e}")

st.title("Weather API Playground")

with st.sidebar:
    st.sidebar.title("Settings")
    with st.form("weather_form"):
        city = st.text_input("Enter a city", "New York")
        selected_option = st.radio("Select an option", ["Weather", "Forecast"])
        days = 3
        if selected_option == "Forecast":
            days = st.slider("Select the number of days", min_value=1, max_value=14, value=3)
        submit_label = "Get Weather" if selected_option == "Weather" else "Get Forecast"
        submitted = st.form_submit_button(submit_label)

if submitted:
    handle_submission(selected_option, city, days)
