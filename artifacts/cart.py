# import streamlit as st
# import requests

# # -----------------------------
# # Product Catalog & Pricing
# # -----------------------------
# PRODUCT_CATALOG = {
#     "Pulses": ["Toor Dal", "Moong Dal", "Masoor Dal", "Urad Dal", "Chana Dal"],
#     "Millets": ["Ragi", "Bajra", "Jowar", "Foxtail Millet", "Little Millet"],
#     "Vegetables": ["Tomato", "Potato", "Onion", "Carrot", "Cabbage", "Beans", "Cauliflower", "Capsicum", "Spinach", "Garlic"],
#     "Others": ["Rice", "Wheat", "Sugar", "Salt", "Green Tea"]
# }

# PRICE_LIST = {item: (i + 1) * 10 for i, category in enumerate(PRODUCT_CATALOG.values()) for item in category}

# # -----------------------------
# # API Key for API Ninjas
# # -----------------------------
# API_KEY = 'wapQ2oOEmdDJ5sHyP8+HCA==7wwCvqvY2e2ZHsXC'
# COUNTRY = "India"

# # -----------------------------
# # Function to Get Coordinates
# # -----------------------------
# def get_coordinates(place_name, country):
#     if not place_name.strip():
#         return None
#     url = f'https://api.api-ninjas.com/v1/geocoding?city={place_name}&country={country}'
#     headers = {'X-Api-Key': API_KEY}
#     response = requests.get(url, headers=headers)
#     if response.status_code == 200:
#         data = response.json()
#         if data:
#             return data[0].get('latitude'), data[0].get('longitude')
#     return None


# # -----------------------------
# # HUBS Section
# # -----------------------------

# HUBS = [
#     {"name": "Ghatkesar", "lat": 17.454821850293495, "lon": 78.67794189437248},
#     {"name": "Moinabad", "lat": 17.32868726305344, "lon": 78.2746333279284},
#     {"name": "Dundigal", "lat": 17.636195473447525, "lon": 78.39854445175519},
#     {"name": "Munirabad", "lat": 17.601336584412408, "lon": 78.51897050103355},
#     {"name": "Kathedan", "lat": 17.313630995207333, "lon": 78.43508143825859},
#     {"name": "Patancheruvu", "lat": 17.52911724220248, "lon": 78.27076634073453},
# ]


# def cart_section():
#     st.header("🧺 Your Cart & Checkout")

#     if "cart" not in st.session_state:
#         st.session_state.cart = {}

#     cart = st.session_state.cart

#     # 🔁 Recently Ordered Items
#     if "order_details" in st.session_state:
#         last_order = st.session_state.order_details
#         with st.container(border=True):
#             st.subheader("🕓 Recently Ordered")
#             st.markdown(f"**Drop:** {last_order['drop']}  \n**Pickup:** {last_order['pickup']}  \n**Total:** ₹{last_order['total_amount']}")
#             for item, qty in last_order["items"].items():
#                 st.markdown(f"- {item} × {qty}")
#             if st.button("🔁 Reorder"):
#                 st.session_state.cart = last_order["items"].copy()
#                 st.success("Items added back to cart.")
#                 st.rerun()

#     # 🛒 Current Cart Items
#     if not cart:
#         st.info("Cart is empty. Please add items from the Order section.")
#         return

#     st.subheader("🛒 Items in Cart")
#     total = 0
#     for item, qty in cart.items():
#         price = PRICE_LIST.get(item, 0)
#         item_total = qty * price
#         total += item_total

#         col1, col2, col3, col4 = st.columns([3, 1, 1, 2])
#         with col1:
#             st.write(f"🔹 {item}")
#         with col2:
#             if st.button("➖", key=f"cart_minus_{item}"):
#                 cart[item] -= 1
#                 if cart[item] <= 0:
#                     del cart[item]
#                 st.rerun()
#         with col3:
#             if st.button("➕", key=f"cart_plus_{item}"):
#                 cart[item] += 1
#                 st.rerun()
#         with col4:
#             st.write(f"Qty: {qty} | ₹{item_total}")

#     st.markdown("---")
#     st.subheader("📍 Delivery Details")

#     # Show hub options note
#     hub_names = [h["name"] for h in HUBS]
#     st.markdown(f"**Note:** Pickup must be from one of these hubs: `{', '.join(hub_names)}`")

#     pickup = st.text_input("Pickup Location (leave empty for nearest hub)")
#     drop = st.text_input("Drop Location (required)")

#     pickup_coords, drop_coords = None, None

#     # Get Drop Coordinates
#     if drop:
#         drop_coords = get_coordinates(drop, COUNTRY)
#         if drop_coords:
#             st.info(f"📍 Drop Coordinates: {drop_coords}")

#     # Get Pickup Coordinates (if provided & valid)
#     if pickup:
#         if pickup not in hub_names:
#             st.error("❌ Pickup location must be from the available hubs list.")
#             return
#         pickup_coords = get_coordinates(pickup, COUNTRY)
#         if pickup_coords:
#             st.info(f"📍 Pickup Coordinates: {pickup_coords}")

#     # Auto-select nearest hub if pickup not provided
#     if not pickup and drop_coords:
#         # Find nearest hub
#         from math import radians, sin, cos, sqrt, atan2
#         min_dist, nearest_hub = float("inf"), None
#         for hub in HUBS:
#             dist = sqrt(
#                 (hub["lat"] - drop_coords[0])**2 +
#                 (hub["lon"] - drop_coords[1])**2
#             )
#             if dist < min_dist:
#                 min_dist = dist
#                 nearest_hub = hub
#         pickup = nearest_hub["name"]
#         pickup_coords = (nearest_hub["lat"], nearest_hub["lon"])
#         st.info(f"✅ Auto-selected nearest hub: **{pickup}** ({pickup_coords})")

#     if not drop:
#         st.warning("Please enter a drop location.")
#         return

#     st.markdown("---")
#     st.subheader("💳 Total Amount")
#     st.success(f"₹{total}")

#     if st.button("✅ Confirm & Checkout"):
#         st.session_state.order_details = {
#             "pickup": pickup,
#             "pickup_coords": pickup_coords,
#             "drop": drop,
#             "drop_coords": drop_coords,
#             "items": cart.copy(),
#             "total_amount": total
#         }
#         st.success("Order placed successfully!")
#         st.json(st.session_state.order_details)
#         st.session_state.cart = {}

# -----------------------------
# Cart Section
# -----------------------------
# def cart_section():
#     st.header("🧺 Your Cart & Checkout")

#     if "cart" not in st.session_state:
#         st.session_state.cart = {}

#     cart = st.session_state.cart

#     # 🔁 Recently Ordered Items
#     if "order_details" in st.session_state:
#         last_order = st.session_state.order_details
#         with st.container(border=True):
#             st.subheader("🕓 Recently Ordered")
#             st.markdown(f"**Drop:** {last_order['drop']}  \n**Pickup:** {last_order['pickup']}  \n**Total:** ₹{last_order['total_amount']}")
#             for item, qty in last_order["items"].items():
#                 st.markdown(f"- {item} × {qty}")
#             if st.button("🔁 Reorder"):
#                 st.session_state.cart = last_order["items"].copy()
#                 st.success("Items added back to cart.")
#                 st.rerun()

#     # 🛒 Current Cart Items
#     if not cart:
#         st.info("Cart is empty. Please add items from the Order section.")
#         return

#     st.subheader("🛒 Items in Cart")
#     total = 0
#     for item, qty in cart.items():
#         price = PRICE_LIST.get(item, 0)
#         item_total = qty * price
#         total += item_total

#         col1, col2, col3, col4 = st.columns([3, 1, 1, 2])
#         with col1:
#             st.write(f"🔹 {item}")
#         with col2:
#             if st.button("➖", key=f"cart_minus_{item}"):
#                 cart[item] -= 1
#                 if cart[item] <= 0:
#                     del cart[item]
#                 st.rerun()
#         with col3:
#             if st.button("➕", key=f"cart_plus_{item}"):
#                 cart[item] += 1
#                 st.rerun()
#         with col4:
#             st.write(f"Qty: {qty} | ₹{item_total}")

#     st.markdown("---")
#     st.subheader("📍 Delivery Details")

#     pickup = st.text_input("Pickup Location (leave empty for nearest hub)")
#     drop = st.text_input("Drop Location (required)")

#     pickup_coords, drop_coords = None, None
#     if pickup:
#         pickup_coords = get_coordinates(pickup, COUNTRY)
#         if pickup_coords:
#             st.info(f"📍 Pickup Coordinates: {pickup_coords}")
#     if drop:
#         drop_coords = get_coordinates(drop, COUNTRY)
#         if drop_coords:
#             st.info(f"📍 Drop Coordinates: {drop_coords}")

#     if not drop:
#         st.warning("Please enter a drop location.")
#         return

#     if not pickup:
#         pickup = "Nearest Hub (Auto-Selected)"

#     st.markdown("---")
#     st.subheader("💳 Total Amount")
#     st.success(f"₹{total}")

#     if st.button("✅ Confirm & Checkout"):
#         st.session_state.order_details = {
#             "pickup": pickup,
#             "pickup_coords": pickup_coords,
#             "drop": drop,
#             "drop_coords": drop_coords,
#             "items": cart.copy(),
#             "total_amount": total
#         }
#         st.success("Order placed successfully!")
#         st.json(st.session_state.order_details)
#         st.session_state.cart = {}
