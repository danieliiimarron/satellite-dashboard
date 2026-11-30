import streamlit as st
from satellite import Satellite

st.set_page_config(
    page_title="Satellite Mission Control",
    page_icon="🛰️",
    layout="wide"
)

if "satellite" not in st.session_state:
    st.session_state.satellite = Satellite("SAT-01")

satellite1 = st.session_state.satellite

st.title("Satellite Mission Control")
st.subheader("Satellite Health Monitoring System")

st.write(f"Satellite: {satellite1.name}")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("Battery Charge", f"{satellite1.battery:.1f}%")

with col2:
    st.metric("Temperature", f"{satellite1.temperature:.1f} °C")

with col3:
    st.metric("Mission Time", f"{satellite1.elapsed_time} min")

with col4:
    st.metric("Operating Mode", f"{satellite1.mode}")

st.divider()

if satellite1.destroyed:
    st.error("CRITICAL FAILURE: Satellite destroyed!")
    st.subheader("SIGNAL LOST")
    st.write("Houston, we have a slightly bigger problem.")
    st.caption("Satellite successfully converted into multiple smaller satellites.")

st.subheader("Simulation Controls")

sunlight = st.checkbox(
    "Sunlight Available",
    value=satellite1.sunlight
)

satellite1.sunlight = sunlight

if st.button("Advance 10 Minutes", disabled=satellite1.destroyed):
    satellite1.advance_time()
    st.rerun()

st.divider()

if st.button("Reset Simulation"):
    st.session_state.satellite = Satellite("SAT-01")
    st.rerun()