
import streamlit as st
import requests
from streamlit_folium import st_folium
import folium

# -----------------------------
# Product Catalog & Pricing
# -----------------------------
PRODUCT_CATALOG = {
    "Pulses": ["Toor Dal", "Moong Dal", "Masoor Dal", "Urad Dal", "Chana Dal"],
    "Millets": ["Ragi", "Bajra", "Jowar", "Foxtail Millet", "Little Millet"],
    "Vegetables": ["Tomato", "Potato", "Onion", "Carrot", "Cabbage", "Beans", "Cauliflower", "Capsicum", "Spinach", "Garlic"],
    "Others": ["Rice", "Wheat", "Sugar", "Salt", "Green Tea"]
}

PRICE_LIST = {item: (i + 1) * 10 for i, category in enumerate(PRODUCT_CATALOG.values()) for item in category}

API_KEY = 'wapQ2oOEmdDJ5sHyP8+HCA==7wwCvqvY2e2ZHsXC'
COUNTRY = "India"

# -----------------------------
# Function to Get Coordinates
# -----------------------------
def get_coordinates(place_name, country):
    if not place_name.strip():
        return None
    url = f'https://api.api-ninjas.com/v1/geocoding?city={place_name}&country={country}'
    headers = {'X-Api-Key': API_KEY}
    response = requests.get(url, headers=headers)
    if response.status_code == 200:
        data = response.json()
        if data:
            return data[0].get('latitude'), data[0].get('longitude')
    return None

# -----------------------------
# HUBS Section
# -----------------------------
HUBS = [
    {"name": "Shankarpalle", "lat": 17.45398150477494, "lon": 78.13077839383605},
    {"name": "Moinabad", "lat": 17.32868726305344, "lon": 78.2746333279284},
    {"name": "Dundigal", "lat": 17.636195473447525, "lon": 78.39854445175519},
    {"name": "Munirabad", "lat": 17.601336584412408, "lon": 78.51897050103355},
    {"name": "Vanasthalipuram", "lat": 17.32381197931301, "lon": 78.58234186476164},
    {"name": "Patancheruvu", "lat": 17.52911724220248, "lon": 78.27076634073453},
    {"name": "Nagaram", "lat": 17.488452931409196, "lon": 78.60989921268586},
]

# -----------------------------
# CART SECTION
# -----------------------------
def cart_section():
    st.header("🧺 Your Cart & Checkout")

    # Session state for cart and coords
    if "cart" not in st.session_state:
        st.session_state.cart = {}
    if "drop_coords" not in st.session_state:
        st.session_state.drop_coords = None
    if "pickup_coords" not in st.session_state:
        st.session_state.pickup_coords = None
    if "show_map" not in st.session_state:
        st.session_state.show_map = False

    cart = st.session_state.cart

    # 🔁 Recently Ordered Items
    if "order_details" in st.session_state:
        last_order = st.session_state.order_details
        with st.container(border=True):
            st.subheader("🕓 Recently Ordered")
            st.markdown(f"**Drop:** {last_order['drop']}  \n**Pickup:** {last_order['pickup']}  \n**Total:** ₹{last_order['total_amount']}")
            for item, qty in last_order["items"].items():
                st.markdown(f"- {item} × {qty}")
            if st.button("🔁 Reorder"):
                st.session_state.cart = last_order["items"].copy()
                st.success("Items added back to cart.")
                st.rerun()

    if not cart:
        st.info("Cart is empty. Please add items from the Order section.")
        return

    # Show cart items
    st.subheader("🛒 Items in Cart")
    total = 0
    for item, qty in cart.items():
        price = PRICE_LIST.get(item, 0)
        item_total = qty * price
        total += item_total

        col1, col2, col3, col4 = st.columns([3, 1, 1, 2])
        with col1:
            st.write(f"🔹 {item}")
        with col2:
            if st.button("➖", key=f"cart_minus_{item}"):
                cart[item] -= 1
                if cart[item] <= 0:
                    del cart[item]
                st.rerun()
        with col3:
            if st.button("➕", key=f"cart_plus_{item}"):
                cart[item] += 1
                st.rerun()
        with col4:
            st.write(f"Qty: {qty} | ₹{item_total}")

    st.markdown("---")
    st.subheader("📍 Delivery Details")

    # Pickup / Drop inputs
    hub_names = [h["name"] for h in HUBS]
    st.markdown(f"**Note:** Pickup must be from one of these hubs: `{', '.join(hub_names)}`")

    pickup = st.text_input("Pickup Location (leave empty for nearest hub)")
    drop = st.text_input("Drop Location (required)")

    # Map selection button
    if st.button("🗺️ Select on Map"):
        st.session_state.show_map = True

    # Show map if requested
    if st.session_state.show_map:
        st.info("Click a location on the map to set as Drop Location")
        m = folium.Map(location=[20.5937, 78.9629], zoom_start=5)
        m.add_child(folium.LatLngPopup())
        map_data = st_folium(m, width=700, height=500)

        if map_data and "last_clicked" in map_data and map_data["last_clicked"] is not None:
            lat = map_data["last_clicked"]["lat"]
            lon = map_data["last_clicked"]["lng"]
            st.session_state.drop_coords = (lat, lon)
            st.success(f"📍 Drop Location Selected: {st.session_state.drop_coords}")
            st.session_state.show_map = False

    # Get coords from text if not selected on map
    # if drop and not st.session_state.drop_coords:
    #     coords = get_coordinates(drop, COUNTRY)
    #     if coords:
    #         st.session_state.drop_coords = coords
    #         st.info(f"📍 Drop Coordinates: {coords}")
    # Always fetch coords from text input if user types something new
    if drop:
        coords = get_coordinates(drop, COUNTRY)
        if coords:
            st.session_state.drop_coords = coords
            st.info(f"📍 Drop Coordinates: {coords}")
        else:
            st.warning(f"❌ Could not fetch coordinates for '{drop}'. Please check spelling.")


    drop_coords = st.session_state.drop_coords

    # Auto-select nearest hub if pickup empty
    if not pickup and drop_coords:
        from math import sqrt
        min_dist, nearest_hub = float("inf"), None
        for hub in HUBS:
            dist = sqrt((hub["lat"] - drop_coords[0])**2 + (hub["lon"] - drop_coords[1])**2)
            if dist < min_dist:
                min_dist = dist
                nearest_hub = hub
        pickup = nearest_hub["name"]
        st.session_state.pickup_coords = (nearest_hub["lat"], nearest_hub["lon"])
        st.info(f"✅ Auto-selected nearest hub: **{pickup}** ({st.session_state.pickup_coords})")
    else:
        if pickup:
            st.session_state.pickup_coords = get_coordinates(pickup, COUNTRY)

    pickup_coords = st.session_state.pickup_coords

    if not drop and not drop_coords:
        st.warning("Please enter or select a drop location.")
        return

    st.markdown("---")
    st.subheader("💳 Total Amount")
    st.success(f"₹{total}")

    # Checkout
    if st.button("✅ Confirm & Checkout"):
        st.session_state.order_details = {
            "pickup": pickup,
            "pickup_coords": pickup_coords,
            "drop": drop if drop else f"Lat: {drop_coords[0]}, Lon: {drop_coords[1]}",
            "drop_coords": drop_coords,
            "items": cart.copy(),
            "total_amount": total
        }
        st.success("Order placed successfully!")
        st.json(st.session_state.order_details)
        st.session_state.cart = {}


