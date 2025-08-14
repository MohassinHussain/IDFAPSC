# your_orders.py
import streamlit as st

def your_orders_section():
    st.header("📦 Your Orders")

    if "order_details" not in st.session_state or not st.session_state.order_details:
        st.info("You haven't placed any orders yet.")
        return

    order = st.session_state.order_details

    st.subheader("🛍️ Ordered Items")
    for item, qty in order["items"].items():
        st.write(f"🔹 {item} × {qty}")

    st.subheader("📍 Delivery Info")
    st.write(f"**Pickup:** {order['pickup']}")
    st.write(f"**Drop:** {order['drop']}")

    st.subheader("💰 Total Amount")
    st.success(f"₹{order['total_amount']}")
