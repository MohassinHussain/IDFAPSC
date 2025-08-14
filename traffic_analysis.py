# traffic_analysis.py
import streamlit as st
import requests
import pydeck as pdk

# 🔑 Your TomTom API Key
TOMTOM_API_KEY = "B2675DXKzSR0IZjzQ7kowDLCI5HQpcjo"

# -----------------------------
# Calculate Route Distance & Coordinates
# -----------------------------
def cal_route_distance(start_lat, start_long, end_lat, end_long):
    url = f"https://api.tomtom.com/routing/1/calculateRoute/{start_lat},{start_long}:{end_lat},{end_long}/json?key={TOMTOM_API_KEY}"
    response = requests.get(url)
    if response.status_code == 200:
        data = response.json()
        summary = data["routes"][0]["summary"]
        legs = data["routes"][0]["legs"][0]["points"]

        # Extract route coordinates in [lon, lat] format for pydeck
        route_coords = [[p["longitude"], p["latitude"]] for p in legs]

        return {
            "lengthInMeters": summary.get("lengthInMeters"),
            "travelTimeInSeconds": summary.get("travelTimeInSeconds"),
            "trafficDelayInSeconds": summary.get("trafficDelayInSeconds"),
            "route_coords": route_coords
        }
    else:
        st.error(f"Error fetching route: {response.status_code} - {response.text}")
        return None

# -----------------------------
# Calculate Traffic Flow (Near Destination)
# -----------------------------
def cal_traffic_flow(end_lat, end_long):
    url = f"https://api.tomtom.com/traffic/services/4/flowSegmentData/absolute/10/json?point={end_lat},{end_long}&key={TOMTOM_API_KEY}"
    response = requests.get(url)
    if response.status_code == 200:
        data = response.json()
        flow_data = data.get("flowSegmentData", {})
        return {
            "currentSpeed": flow_data.get("currentSpeed"),
            "freeFlowSpeed": flow_data.get("freeFlowSpeed"),
            "currentTravelTime": flow_data.get("currentTravelTime"),
            "freeFlowTravelTime": flow_data.get("freeFlowTravelTime"),
            "confidence": flow_data.get("confidence")
        }
    else:
        st.error(f"Error fetching traffic flow: {response.status_code} - {response.text}")
        return None

# -----------------------------
# Main Streamlit Section
# -----------------------------
def traffic_analysis_section():
    st.header("🚦 Traffic Analysis & Route Map")

    if "order_details" not in st.session_state or not st.session_state.order_details.get("pickup_coords") or not st.session_state.order_details.get("drop_coords"):
        st.warning("⚠️ Please place an order first in the cart to get pickup and drop coordinates.")
        return

    order = st.session_state.order_details
    pickup_lat, pickup_long = order["pickup_coords"]
    drop_lat, drop_long = order["drop_coords"]

    # 🛣️ Route Info
    st.subheader("📍 Route Distance & Time")
    route_info = cal_route_distance(pickup_lat, pickup_long, drop_lat, drop_long)
    if route_info:
        st.write(f"**Distance:** {route_info['lengthInMeters']/1000:.2f} km")
        st.write(f"**Estimated Travel Time:** {route_info['travelTimeInSeconds']/60:.1f} minutes")
        st.write(f"**Traffic Delay:** {route_info['trafficDelayInSeconds']/60:.1f} minutes")

        # 📍 Show Route on Map
        route_layer = pdk.Layer(
            "PathLayer",
            data=[{"path": route_info["route_coords"], "name": "Delivery Route"}],
            get_path="path",
            get_color=[255, 0, 0],
            width_scale=3,
            width_min_pixels=2,
        )

        pickup_layer = pdk.Layer(
            "ScatterplotLayer",
            data=[{"lat": pickup_lat, "lon": pickup_long}],
            get_position='[lon, lat]',
            get_fill_color=[0, 255, 0],
            get_radius=100,
        )

        drop_layer = pdk.Layer(
            "ScatterplotLayer",
            data=[{"lat": drop_lat, "lon": drop_long}],
            get_position='[lon, lat]',
            get_fill_color=[0, 0, 255],
            get_radius=100,
        )

        view_state = pdk.ViewState(latitude=pickup_lat, longitude=pickup_long, zoom=6)
        r = pdk.Deck(layers=[route_layer, pickup_layer, drop_layer], initial_view_state=view_state)
        st.pydeck_chart(r)

    # 🚦 Traffic Info
    st.subheader("🚗 Traffic Flow (Near Destination)")
    traffic_info = cal_traffic_flow(drop_lat, drop_long)
    if traffic_info:
        st.write(f"**Current Speed:** {traffic_info['currentSpeed']} km/h")
        st.write(f"**Free Flow Speed:** {traffic_info['freeFlowSpeed']} km/h")
        st.write(f"**Current Travel Time:** {traffic_info['currentTravelTime']} sec")
        st.write(f"**Free Flow Travel Time:** {traffic_info['freeFlowTravelTime']} sec")
        st.write(f"**Confidence:** {traffic_info['confidence']*100:.1f}%")
