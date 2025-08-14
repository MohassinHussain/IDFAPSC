# main.py
import streamlit as st
from order import orders_section
from cart import cart_section
from your_orders import your_orders_section
from traffic_analysis import traffic_analysis_section
from hubs import hubs_section

st.set_page_config(page_title="Smart Agro Delivery", layout="wide")
st.title("🌱 Smart Agricultural Delivery System")

page = st.sidebar.radio("Navigate", ["Order", "Cart", "Traffic", "Track", "Hubs", "Weather", "Satisfaction", "Vehicle"])

if page == "Order":
    orders_section()
elif page == "Cart":
    cart_section()
elif page == "Your Orders":
    your_orders_section()
elif page == "Traffic":
    traffic_analysis_section()
elif page == "Hubs":
    hubs_section()


# distance_covered += current_speed * time_interval
# 