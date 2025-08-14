import streamlit as st
import pandas as pd
import pydeck as pdk
import requests
from geopy.distance import geodesic
from sklearn.cluster import KMeans
from sklearn.ensemble import RandomForestClassifier

# --------------------------
# Candidate hubs (fixed)
# --------------------------
CANDIDATE_HUBS = [
    {"name": "Patancheruvu", "lat": 17.532205480865283, "lon": 78.26951246412276},
    {"name": "Moinabad", "lat": 17.328441657561356, "lon": 78.27510952675667},
    {"name": "Vanasthalipuram", "lat": 17.32381197931301, "lon": 78.58234186476164},
    {"name": "Ghatkesar", "lat": 17.45990914602884, "lon": 78.6856960797926},
    {"name": "Munirabad", "lat": 17.599954684571976, "lon": 78.51667942014629},
    {"name": "Dundigal", "lat": 17.638087692584346, "lon": 78.40377295155105},
    {"name": "Shankarpalle", "lat": 17.45398150477494, "lon": 78.13077839383605},
    {"name": "Kathedan", "lat": 17.31993727199354, "lon": 78.42911880155178},
    {"name": "Nagaram", "lat": 17.488452931409196, "lon": 78.60989921268586}
]

@st.cache_data
def load_data():
    return pd.read_csv("data/hyderabad_agri_demand_dataset.csv")

@st.cache_data
def geocode_places(place_names):
    API_KEY = "wapQ2oOEmdDJ5sHyP8+HCA==7wwCvqvY2e2ZHsXC"  # API Ninjas
    coords_map = {}
    for place in place_names:
        url = f"https://api.api-ninjas.com/v1/geocoding?city={place}&country=India"
        headers = {'X-Api-Key': API_KEY}
        r = requests.get(url, headers=headers)
        if r.status_code == 200 and r.json():
            coords = r.json()[0]
            coords_map[place] = (coords["latitude"], coords["longitude"])
    return coords_map

# --------------------------
# Step 1: Hub Optimization using KMeans
# --------------------------


def optimize_hubs_with_kmeans(df, coords_map, n_hubs=6):
    df["lat"] = df["place_name"].map(lambda v: coords_map.get(v, (None, None))[0])
    df["lon"] = df["place_name"].map(lambda v: coords_map.get(v, (None, None))[1])
    df = df.dropna(subset=["lat", "lon"])

    kmeans = KMeans(n_clusters=n_hubs, random_state=42, n_init=10)
    df["hub_cluster"] = kmeans.fit_predict(df[["lat", "lon"]])

    hubs = []
    used_hubs = set()

    for cluster_id, center in enumerate(kmeans.cluster_centers_):
        center_lat, center_lon = center

        # Find nearest hub that hasn't been used yet
        nearest_hub = None
        nearest_dist = float("inf")
        for hub in CANDIDATE_HUBS:
            if hub["name"] in used_hubs:
                continue
            dist = geodesic((center_lat, center_lon), (hub["lat"], hub["lon"])).km
            if dist < nearest_dist:
                nearest_dist = dist
                nearest_hub = hub

        if nearest_hub:
            used_hubs.add(nearest_hub["name"])
            hubs.append({
                "cluster": cluster_id,
                "hub_name": nearest_hub["name"],
                "lat": nearest_hub["lat"],
                "lon": nearest_hub["lon"]
            })

    return df, hubs


# --------------------------
# Step 2: Classify Items to Hubs
# --------------------------
def classify_items_to_hubs(df):
    df = df.dropna(subset=["hub_cluster"])
    features = pd.get_dummies(df[["season", "month", "weather", "traffic"]])
    target = df["hub_cluster"]

    clf = RandomForestClassifier(random_state=42)
    clf.fit(features, target)

    predictions = clf.predict(features)
    df["predicted_cluster"] = predictions

    hub_items = (
        df.groupby("predicted_cluster")["product"]
        .apply(lambda x: ", ".join(x.value_counts().head(5).index))
        .to_dict()
    )
    return hub_items

# --------------------------
# Streamlit UI
# --------------------------
def hubs_section():
    st.header("🏢 Optimized Hub Locations (ML-based)")

    df = load_data()
    coords_map = geocode_places(df["place_name"].unique().tolist())

    df, hubs = optimize_hubs_with_kmeans(df, coords_map, n_hubs=6)
    hub_items = classify_items_to_hubs(df)

    for hub in hubs:
        hub["items"] = hub_items.get(hub["cluster"], "")

    st.session_state.optimized_hubs = hubs
    st.subheader("📊 Hub Locations & Items Stored")
    st.dataframe(pd.DataFrame(hubs))

    hub_layer = pdk.Layer(
        "ScatterplotLayer",
        data=hubs,
        get_position='[lon, lat]',
        get_fill_color=[255, 165, 0],
        get_radius=1000,
        pickable=True,
    )
    avg_lat = sum(h["lat"] for h in hubs) / len(hubs)
    avg_lon = sum(h["lon"] for h in hubs) / len(hubs)
    view_state = pdk.ViewState(latitude=avg_lat, longitude=avg_lon, zoom=10)

    tooltip = {"text": "{hub_name}\nItems: {items}"}
    r = pdk.Deck(layers=[hub_layer], initial_view_state=view_state, tooltip=tooltip)
    st.pydeck_chart(r)
