import streamlit as st
from streamlit_globe import streamlit_globe

def render_location_globe(location: dict, city_name: str):
    if not location:
        return
    lat = location.get("lat")
    lng = location.get("lng")
    if lat is None or lng is None:
        return

    st.write("latitude:", lat, "longitude:", lng)
    pointsData=[{"lat": lat, "lng": lng, "size": 0.3, "color": "red"}]
    labelsData=[{"lat": lat, "lng": lng, "size": 0.3, "color": "red", "text": city_name}]
    streamlit_globe(pointsData=pointsData, labelsData=labelsData, daytime="day", width=800, height=600)

def render_weather_results(data: dict):
    current = data.get("current", {})

    st.subheader("Current Weather")
    st.write(f"Temperature: {current.get('temp_f', 'N/A')}°F")
    st.write(f"Condition: {current.get('condition', {}).get('text', 'N/A')}")
    st.write(f"Humidity: {current.get('humidity', 'N/A')}%")
    st.write(f"Wind Speed: {current.get('wind_mph', 'N/A')} mph")
    st.write(f"Pressure: {current.get('pressure_mb', 'N/A')} mb")
    st.write(f"Visibility: {current.get('vis_km', 'N/A')} km")
    st.write(f"Last Updated: {current.get('last_updated', 'N/A')}")

def render_forecast_results(data: dict):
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

def render_snapshot_results(data: dict):
    st.subheader("Snapshot")
    st.write(f"City: {data.get('city', 'N/A')}")
    st.write(f"Lat: {data.get('lat', 'N/A')}")
    st.write(f"Lng: {data.get('lng', 'N/A')}")
    st.write(f"Created At: {data.get('created_at', 'N/A')}")