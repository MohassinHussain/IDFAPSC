# orders.py
import streamlit as st

PRODUCT_CATALOG = {
    "Pulses": ["Toor Dal", "Moong Dal", "Masoor Dal", "Urad Dal", "Chana Dal"],
    "Millets": ["Ragi", "Bajra", "Jowar", "Foxtail Millet", "Little Millet"],
    "Vegetables": ["Tomato", "Potato", "Onion", "Carrot", "Cabbage", "Beans", "Cauliflower", "Capsicum", "Spinach", "Garlic"],
    "Others": ["Rice", "Wheat", "Sugar", "Salt", "Green Tea"]
}

# Fake pricing (can be replaced by database or CSV)
PRICE_LIST = {item: (i + 1) * 10 for i, category in enumerate(PRODUCT_CATALOG.values()) for item in category}


def initialize_cart():
    if "cart" not in st.session_state:
        st.session_state.cart = {}

def add_to_cart(item):
    st.session_state.cart[item] = st.session_state.cart.get(item, 0) + 1

def remove_from_cart(item):
    if item in st.session_state.cart:
        st.session_state.cart[item] -= 1
        if st.session_state.cart[item] <= 0:
            del st.session_state.cart[item]

def orders_section():
    st.header("🛒 Browse & Select Items")

    initialize_cart()

    category = st.selectbox("Choose a Product Category", list(PRODUCT_CATALOG.keys()))
    st.subheader(f"{category} Items")

    items = PRODUCT_CATALOG[category]

    for i in range(0, len(items), 3):
        cols = st.columns(3)
        for idx, item in enumerate(items[i:i+3]):
            with cols[idx]:
                with st.container(border=True):
                    st.markdown(f"### {item}")
                    st.markdown(f"💰 ₹{PRICE_LIST[item]}")
                    
                    # Quantity display row
                    col1, col2, col3 = st.columns([1, 1, 1])
                    
                    with col1:
                        st.button("➖", key=f"minus_{item}", on_click=remove_from_cart, args=(item,))
                    with col2:
                        qty = st.session_state.cart.get(item, 0)
                        st.markdown(f"<div style='text-align:center;font-size:18px;font-weight:bold;'>{qty}</div>", unsafe_allow_html=True)
                    with col3:
                        st.button("➕", key=f"plus_{item}", on_click=add_to_cart, args=(item,))
# AIzaSyAeiDswsXJUQseTMUIW9i5tTjQS6ADEI4E