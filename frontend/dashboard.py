import streamlit as st
st.set_page_config(page_title="Weather Dashboard", page_icon=":sunny:", initial_sidebar_state="expanded")

import requests
from routes import render_location_globe, render_weather_results, render_forecast_results, render_snapshot_results
from services import fetch_location, fetch_weather, fetch_forecast, save_snapshot, get_snapshots, clear_snapshots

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

        st.success("Snapshot saved.")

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
    
    if st.button("Clear all snapshots"):
        try:
            clear_snapshots(BACKEND_URL, REQUEST_TIMEOUT)
            st.write("No snapshots left.")
            st.success("All snapshots cleared.")
        except requests.HTTPError as e:
            if e.response is not None:
                st.warning(f"Snapshots error: {e.response.text}")
            else:
                st.warning("Snapshots error.")
        except requests.RequestException as e:
            st.warning(f"Snapshots request failed: {e}")

    
    with st.expander("Previous searches", expanded=False):
        try:
            snapshots = get_snapshots(BACKEND_URL, REQUEST_TIMEOUT)
            if not snapshots:
                st.write("No saved searches yet.")
            else:
                for snapshot in snapshots:
                    render_snapshot_results(snapshot)
        except requests.HTTPError as e:
            if e.response is not None:
                st.warning(f"Snapshots error: {e.response.text}")
            else:
                st.warning("Snapshots error.")
        except requests.RequestException as e:
            st.warning(f"Snapshots request failed: {e}")

if submitted:
    handle_submission(selected_option, city, days)
