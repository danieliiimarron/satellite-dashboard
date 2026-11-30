import streamlit as st
from satellite import Satellite
import base64
import streamlit.components.v1 as components

def play_explosion():
    with open("assets/explosion.gif", "rb") as file:
        gif = base64.b64encode(file.read()).decode()

    with open("assets/explosion.mp3", "rb") as file:
        audio = base64.b64encode(file.read()).decode()

    components.html(f"""
        <script>
            const existingOverlay = parent.document.getElementById("explosion-overlay");

            if (existingOverlay) {{
                existingOverlay.remove();
            }}

            const overlay = parent.document.createElement("div");
            overlay.id = "explosion-overlay";

            overlay.style.cssText = `
                position: fixed;
                inset: 0;
                z-index: 999999;
                background: transparent;
                pointer-events: none;
                display: flex;
                align-items: center;
                justify-content: center;
            `;

            overlay.innerHTML = `
                <img src="data:image/gif;base64,{gif}"
                 style="
                    position: absolute;
                    bottom: -20vh;
                    left: 50%;
                    transform: translateX(-50%);
                    width: 160vw;
                    height: 160vh;
                    object-fit: contain;
                    object-position: bottom center;
     ">

                <audio autoplay>
                    <source src="data:audio/mpeg;base64,{audio}"
                            type="audio/mpeg">
                </audio>
            `;

            parent.document.body.appendChild(overlay);

            const dashboard = parent.document.querySelector(
               '[data-testid="stAppViewContainer"]'
            );

            if (dashboard && !parent.matchMedia(
                "(prefers-reduced-motion: reduce)"
            ).matches) {{
                const frames = [];

                for (let i = 0; i <= 120; i++) {{
                    const intensity = 24 * Math.pow(1 - i / 120, 2);

                    const x = (Math.random() * 2 - 1) * intensity;
                    const y = (Math.random() * 2 - 1) * intensity;
                    const rotation = (Math.random() * 2 - 1)
                                     * intensity / 20;

                    frames.push({{
                        transform: `translate(${{x}}px, ${{y}}px)
                                    rotate(${{rotation}}deg)`
                    }});
                }}

                dashboard.animate(frames, {{
                    duration: 4000,
                    easing: "linear",
                    iterations: 1
                }});
            }}

            parent.setTimeout(() => {{
                const audio = overlay.querySelector("audio");

                if (audio) {{
                    audio.pause();
                }}

                overlay.remove();
            }}, 2750);
        </script>
    """, height=0)

def clear_explosion():
    components.html("""
        <script>
            const overlay = parent.document.getElementById(
                "explosion-overlay"
            );

            if (overlay) {
                const audio = overlay.querySelector("audio");

                if (audio) {
                    audio.pause();
                }

                overlay.remove();
            }
        </script>
    """, height=0)

@st.dialog("⚠ Emergency Confirmation")
def confirm_advance():
    st.error("Are you sure you want to keep going?")

    st.write("The satellite is currently in safe mode.")

    for fault in satellite1.get_faults():
        st.warning(fault)

    if satellite1.safe_mode_time >= Satellite.FAILURE_TIME - 10:
        st.error(
            "WARNING: Continuing may result in "
            "total satellite destruction!"
        )

    col1, col2 = st.columns(2)

    with col1:
        if st.button("Yes, continue"):
            satellite1.advance_time()
            st.rerun()

    with col2:
        if st.button("No, cancel"):
            st.rerun()

@st.dialog("⚠ Safe Mode Activated")
def safe_mode_alert():
    st.error("A critical satellite fault has been detected!")

    for fault in satellite1.get_faults():
        st.warning(fault)

        if fault == "HIGH TEMPERATURE":
            st.write("Disable sunlight or activate emergency cooling.")

        elif fault == "LOW TEMPERATURE":
            st.write("Enable sunlight or activate emergency heating.")

        elif fault == "LOW BATTERY":
            st.write("Enable sunlight or activate the reserve battery.")

    st.error("Resolve all faults before the destruction countdown expires.")

    if st.button("Acknowledge Warning"):
        st.rerun()

st.set_page_config(
    page_title="Satellite Mission Control",
    page_icon="🛰️",
    layout="wide"
)

if "safe_mode_notified" not in st.session_state:
    st.session_state.safe_mode_notified = False

if "explosion_played" not in st.session_state:
    st.session_state.explosion_played = False

if "satellite" not in st.session_state:
    st.session_state.satellite = Satellite("SAT-01")

satellite1 = st.session_state.satellite

if "sunlight_control" not in st.session_state:
    st.session_state.sunlight_control = satellite1.sunlight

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
    if not st.session_state.explosion_played:
        st.session_state.explosion_played = True
        play_explosion()

    st.error("CRITICAL FAILURE: Satellite destroyed!")
    st.subheader("SIGNAL LOST")
    st.write("Houston, we have a slightly bigger problem.")
    st.caption("Satellite successfully converted into multiple smaller satellites.")

else:
    clear_explosion()

st.subheader("Simulation Controls")

sunlight = st.checkbox(
    "Sunlight Available",
    key="sunlight_control",
    disabled=satellite1.destroyed
)

satellite1.sunlight = sunlight

if satellite1.mode == "SAFE MODE":
    st.warning("SAFE MODE ACTIVATED")

    for fault in satellite1.get_faults():
        st.error(f"Fault detected: {fault}")

        if fault == "HIGH TEMPERATURE":
            st.info("Disable sunlight or activate emergency cooling.")

        elif fault == "LOW TEMPERATURE":
            st.info("Enable sunlight or activate emergency heating.")

        elif fault == "LOW BATTERY":
            st.info("Enable sunlight or activate the reserve battery.")

    remaining = Satellite.FAILURE_TIME - satellite1.safe_mode_time

    st.warning(f"Time until failure: {remaining} minutes")

    if remaining <= 10:
        st.error("CRITICAL FAILURE IMMINENT!")
        st.error("Immediate corrective action required!")

        st.audio(
            "assets/siren.mp3",
            format="audio/mpeg",
            autoplay=True,
            loop=True
        )

    st.subheader("Emergency Recovery Systems")

    col1, col2, col3 = st.columns(3)

    with col1:
        if st.button(
            "Emergency Cooling",
            disabled=satellite1.temperature < Satellite.HIGH_TEMP
            or satellite1.battery < 10
        ):
            satellite1.emergency_cooling()
            st.rerun()

    with col2:
        if st.button(
            "Emergency Heating",
            disabled=satellite1.temperature > Satellite.LOW_TEMP
            or satellite1.battery < 10
        ):
            satellite1.emergency_heating()
            st.rerun()

    with col3:
        if st.button(
            "Reserve Battery",
            disabled=not satellite1.reserve_available
            or satellite1.battery > Satellite.LOW_BATTERY
        ):
            satellite1.emergency_power()
            st.rerun()

else:
    st.session_state.safe_mode_notified = False

if satellite1.mode == "SAFE MODE":
    if not st.session_state.safe_mode_notified:
        st.session_state.safe_mode_notified = True
        safe_mode_alert()

if st.button("Advance 10 Minutes", disabled=satellite1.destroyed):
    if satellite1.mode == "SAFE MODE":
        confirm_advance()

    else:
        satellite1.advance_time()
        st.rerun()

st.divider()

def reset_simulation():
    st.session_state.satellite = Satellite("SAT-01")
    st.session_state.explosion_played = False
    st.session_state.safe_mode_notified = False
    st.session_state.sunlight_control = True

st.button(
    "Reset Simulation",
    on_click=reset_simulation
)