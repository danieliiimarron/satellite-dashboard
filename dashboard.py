# ====================================================================
# IMPORTS AND DEPENDENCIES
# ====================================================================

import streamlit as st
from satellite import Satellite
import base64
import streamlit.components.v1 as components
import pandas as pd
import altair as alt
from api import get_iss_data
from datetime import datetime, timezone
import pydeck as pdk
from mission_log import MissionLog
from html import escape
from pathlib import Path

# Locate media assets relative to this Python file,
# regardless of where the application is launched.
ASSETS_DIR = Path(__file__).resolve().parent / "assets"

# ====================================================================
# ISS API CACHING AND ORBITAL HISTORY
# ====================================================================

@st.cache_data(ttl=5, show_spinner=False)
def fetch_iss_data():
    """Fetch orbital data through a short-lived Streamlit cache."""
    return get_iss_data()

def record_iss_position(data):
    """Store unique timestamped ISS readings and limit history to 500 positions."""
    history = st.session_state.iss_history

    if history and history[-1]["timestamp"] == data["timestamp"]:
        return

    history.append({
        "latitude": data["latitude"],
        "longitude": data["longitude"],
        "altitude": data["altitude"],
        "velocity": data["velocity"],
        "timestamp": data["timestamp"]
    })

    if len(history) > 500:
        history.pop(0)

def clear_iss_history():
    """Clear the orbital history independently of the simulated mission."""
    st.session_state.iss_history = []

def refresh_iss_data():
    """Refresh ISS data while preserving the last successful reading if a request fails."""
    new_data = fetch_iss_data()

    if new_data is not None:
        st.session_state.iss_data = new_data
        st.session_state.iss_connection_status = "Connected"
        record_iss_position(new_data)

    else:
        st.session_state.iss_connection_status = "Disconnected"
        fetch_iss_data.clear()

# ====================================================================
# SIMULATED TELEMETRY AND MISSION EVENT MANAGEMENT
# ====================================================================

def record_telemetry(event="Time Advance"):
    """Append a simulated health snapshot and its triggering event to session history."""
    satellite = st.session_state.satellite

    st.session_state.history.append(
        {
            "Time": satellite.elapsed_time,
            "Battery": satellite.battery,
            "Temperature": satellite.temperature,
            "Mode": satellite.mode,
            "Event": event
        }
    )

def log_mission_event(severity, message):
    """Record an event at the current simulated mission time."""
    satellite = st.session_state.satellite

    st.session_state.mission_log.log_event(
        satellite.elapsed_time,
        severity,
        message
    )

def get_satellite_state():
    """Capture the health state needed to compare transitions before and after an action."""
    satellite = st.session_state.satellite

    return {
        "mode": satellite.mode,
        "faults": satellite.get_faults(),
        "safe_mode_time": satellite.safe_mode_time,
        "destroyed": satellite.destroyed
    }

def detect_mission_events(previous_state):

    """Compare state snapshots and log newly detected faults, recoveries and mode changes."""
    current_state = get_satellite_state()

    # Sets make it possible to identify only newly added or removed faults.
    previous_faults = set(previous_state["faults"])
    current_faults = set(current_state["faults"])

    new_faults = current_faults - previous_faults
    resolved_faults = previous_faults - current_faults

    for fault in sorted(new_faults):
        log_mission_event(
            "WARNING",
            f"Fault detected: {fault}"
        )

    for fault in sorted(resolved_faults):
        log_mission_event(
            "SUCCESS",
            f"Fault resolved: {fault}"
        )

    if previous_state["mode"] != current_state["mode"]:

        if current_state["mode"] == "SAFE MODE":
            log_mission_event(
                "WARNING",
                "Safe mode activated."
            )

        elif current_state["mode"] == "NORMAL":
            log_mission_event(
                "SUCCESS",
                "Normal operation restored."
            )

        elif current_state["mode"] == "DESTROYED":
            log_mission_event(
                "CRITICAL",
                "Satellite destroyed. Mission terminated."
            )

    # Warn once when the timer crosses the final ten-minute threshold.
    critical_threshold = Satellite.FAILURE_TIME - 10

    if current_state["mode"] == "SAFE MODE":

        if (
            previous_state["safe_mode_time"] < critical_threshold
            and current_state["safe_mode_time"] >= critical_threshold
        ):
            remaining = (
                Satellite.FAILURE_TIME
                - current_state["safe_mode_time"]
            )

            log_mission_event(
                "CRITICAL",
                f"Critical failure imminent. "
                f"{remaining} minutes remaining."
            )

# ====================================================================
# SIMULATION AND EMERGENCY ACTION ORCHESTRATION
# ====================================================================

def advance_simulation():
    """Advance the model, record telemetry and detect resulting mission events."""
    satellite = st.session_state.satellite

    previous_state = get_satellite_state()

    satellite.advance_time()

    record_telemetry()

    detect_mission_events(previous_state)

def perform_emergency_action(action):

    """Validate and execute an intervention, then record telemetry and resulting transitions."""
    satellite = st.session_state.satellite

    previous_state = get_satellite_state()

    if action == "Emergency Cooling":

        if satellite.destroyed or satellite.temperature < Satellite.HIGH_TEMP or satellite.battery < 10:
            return

        satellite.emergency_cooling()

        log_mission_event(
            "ACTION",
            "Emergency cooling activated."
        )

    elif action == "Emergency Heating":

        if satellite.destroyed or satellite.temperature > Satellite.LOW_TEMP or satellite.battery < 10:
            return

        satellite.emergency_heating()

        log_mission_event(
            "ACTION",
            "Emergency heating activated."
        )

    elif action == "Reserve Power Activated":

        if satellite.destroyed or not satellite.reserve_available or satellite.battery > Satellite.LOW_BATTERY:
            return

        satellite.emergency_power()

        log_mission_event(
            "ACTION",
            "Reserve battery activated."
        )

    else:
        raise ValueError(f"Unknown emergency action: {action}")

    record_telemetry(action)

    detect_mission_events(previous_state)

# ====================================================================
# MISSION CONSOLE HTML RENDERING
# ====================================================================

def render_mission_console(events):

    """Render newest-first, severity-coloured event messages as escaped HTML."""
    console_html = """
    <div style="
        background-color: #101820;
        border: 1px solid #334155;
        border-radius: 10px;
        padding: 16px;
        height: 350px;
        overflow-y: auto;
        font-family: monospace;
        color: #E2E8F0;
    ">
    """

    for event in reversed(events):

        severity = event["Severity"]
        color = MissionLog.SEVERITY_COLORS[severity]

        timestamp = datetime.fromisoformat(
            event["Timestamp"]
        ).strftime("%H:%M:%S")

        mission_time = event["Mission Time"]

        message = escape(event["Message"])

        console_html += f"""
        <div style="
            border-bottom: 1px solid #293544;
            padding: 10px 0;
        ">
            <span style="color: #94A3B8;">
                {timestamp} UTC |
                T+{mission_time:03d} min |
            </span>

            <span style="
                color: {color};
                font-weight: bold;
            ">
                [{severity}]
            </span>

            <div style="margin-top: 5px;">
                {message}
            </div>
        </div>
        """

    console_html += "</div>"

    st.html(console_html)

# ====================================================================
# BROWSER MEDIA EFFECTS
# ====================================================================

def play_explosion():
    """Display an explosion animation when the mission fails."""

    gif_path = ASSETS_DIR / "explosion.gif"
    audio_path = ASSETS_DIR / "explosion.mp3"

    # Media effects are optional. Missing assets must not
    # prevent the dashboard from displaying mission failure.
    if not gif_path.is_file() or not audio_path.is_file():
        return

    with open(gif_path, "rb") as file:
        gif = base64.b64encode(file.read()).decode()

    with open(audio_path, "rb") as file:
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
    """Remove any remaining explosion overlay from the browser."""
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

# ====================================================================
# EMERGENCY DIALOGS
# ====================================================================

@st.dialog("⚠ Emergency Confirmation")
def confirm_advance():
    """Ask for confirmation before advancing a mission already in safe mode."""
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
            advance_simulation()
            st.rerun()

    with col2:
        if st.button("No, cancel"):
            st.rerun()

@st.dialog("⚠ Safe Mode Activated")
def safe_mode_alert():
    """Display recovery guidance when safe mode is first activated."""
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

# ====================================================================
# PAGE CONFIGURATION AND PERSISTENT SESSION STATE
# ====================================================================

st.set_page_config(
    page_title="Satellite Mission Control",
    page_icon="🛰️",
    layout="wide"
)

# Streamlit reruns this script on interactions; session state preserves mission data.
if "safe_mode_notified" not in st.session_state:
    st.session_state.safe_mode_notified = False

if "explosion_played" not in st.session_state:
    st.session_state.explosion_played = False

if "satellite" not in st.session_state:
    st.session_state.satellite = Satellite("SAT-01")

if "iss_data" not in st.session_state:
    st.session_state.iss_data = None

if "iss_connection_status" not in st.session_state:
    st.session_state.iss_connection_status = "Not Connected"

if "iss_history" not in st.session_state:
    st.session_state.iss_history = []

if "mission_log" not in st.session_state:
    st.session_state.mission_log = MissionLog()

    st.session_state.mission_log.log_event(
        0,
        "INFO",
        "Mission SAT-01 initialized."
    )

satellite1 = st.session_state.satellite

if "history" not in st.session_state:
    st.session_state.history = [
        {
            "Time": satellite1.elapsed_time,
            "Battery": satellite1.battery,
            "Temperature": satellite1.temperature,
            "Mode": satellite1.mode,
            "Event": "Mission Initialized"
        }
    ]

if "sunlight_control" not in st.session_state:
    st.session_state.sunlight_control = satellite1.sunlight

# ====================================================================
# MISSION STATUS AND HEALTH METRICS
# ====================================================================

st.title("Satellite Mission Control")

st.caption(
    "Satellite health simulation, emergency recovery, "
    "mission event analysis and live ISS orbital tracking."
)

st.info(
    "Satellite battery, temperature and failure conditions "
    "are simulated. ISS orbital information is retrieved "
    "from a real external API."
)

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

# ====================================================================
# SIMULATION CONTROLS AND EMERGENCY RECOVERY
# ====================================================================

st.subheader("Simulation Controls")

sunlight = st.checkbox(
    "Sunlight Available",
    key="sunlight_control",
    disabled=satellite1.destroyed
)

# Log sunlight changes only when the value actually changes.
if sunlight != satellite1.sunlight:

    if sunlight:
        log_mission_event(
            "INFO",
            "Satellite entered sunlight."
        )

    else:
        log_mission_event(
            "INFO",
            "Satellite entered eclipse."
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

        # Play the warning siren only when the asset is available.
        siren_path = ASSETS_DIR / "siren.mp3"

        if siren_path.is_file():
            st.audio(
                str(siren_path),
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
            perform_emergency_action("Emergency Cooling")
            st.rerun()

    with col2:
        if st.button(
            "Emergency Heating",
            disabled=satellite1.temperature > Satellite.LOW_TEMP
            or satellite1.battery < 10
        ):
            perform_emergency_action("Emergency Heating")
            st.rerun()

    with col3:
        if st.button(
            "Reserve Battery",
            disabled=not satellite1.reserve_available
            or satellite1.battery > Satellite.LOW_BATTERY
        ):
            perform_emergency_action("Reserve Power Activated")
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
        advance_simulation()
        st.rerun()

st.divider()

# ====================================================================
# MISSION RESET
# ====================================================================

def reset_simulation():
    """Start a fresh simulated mission without clearing independent ISS tracking history."""
    st.session_state.satellite = Satellite("SAT-01")
    st.session_state.explosion_played = False
    st.session_state.safe_mode_notified = False
    st.session_state.sunlight_control = True

    if "history" in st.session_state:
        del st.session_state.history

    st.session_state.mission_log.clear_events()

    log_mission_event(
        "INFO",
        "Mission SAT-01 restarted."
    )

st.button(
    "Reset Simulation",
    on_click=reset_simulation
)

st.divider()

# ====================================================================
# TELEMETRY CHARTS AND CSV EXPORT
# ====================================================================

st.subheader("Live Telemetry")

df = pd.DataFrame(st.session_state.history)

df["Reading"] = df.index

emergency_df = df[df["Event"].isin([
    "Emergency Cooling",
    "Emergency Heating",
    "Reserve Power Activated"
])]

col1, col2 = st.columns(2)

with col1:
    st.subheader("Battery Charge History")

    battery_chart = alt.Chart(df).mark_line(
        color="#4C9AFF",
        point=True
    ).encode(
        x=alt.X("Time:Q", title="Mission Time (min)"),
        y=alt.Y(
            "Battery:Q",
            title="Battery Charge (%)",
            scale=alt.Scale(domain=[0, 100])
        ),
        order="Reading:Q",
        tooltip=["Time", "Battery", "Mode"]
    ).properties(height=300)

    battery_threshold = alt.Chart(
        pd.DataFrame({
            "Threshold": [Satellite.LOW_BATTERY]
        })
    ).mark_rule(
        color="red",
        strokeDash=[6, 4]
    ).encode(
        y="Threshold:Q"
    )

    battery_events = alt.Chart(emergency_df).mark_point(
        color="#2ECC71",
        filled=True,
        size=100
    ).encode(
        x="Time:Q",
        y="Battery:Q",
        tooltip=["Time", "Battery", "Event"]
    )

    st.altair_chart(
        battery_chart + battery_threshold + battery_events,
        use_container_width=True
    )

with col2:
    st.subheader("Temperature History")

    temperature_chart = alt.Chart(df).mark_line(
        color="#FFA94D",
        point=True
    ).encode(
        x=alt.X("Time:Q", title="Mission Time (min)"),
        y=alt.Y(
            "Temperature:Q",
            title="Temperature (°C)"
        ),
        order="Reading:Q",
        tooltip=["Time", "Temperature", "Mode"]
    ).properties(height=300)

    temperature_thresholds = alt.Chart(
        pd.DataFrame({
            "Threshold": [
                Satellite.LOW_TEMP,
                Satellite.HIGH_TEMP
            ]
        })
    ).mark_rule(
        color="red",
        strokeDash=[6, 4]
    ).encode(
        y="Threshold:Q"
    )

    temperature_events = alt.Chart(emergency_df).mark_point(
        color="#2ECC71",
        filled=True,
        size=100
    ).encode(
        x="Time:Q",
        y="Temperature:Q",
        tooltip=["Time", "Temperature", "Event"]
    )

    st.altair_chart(
        temperature_chart + temperature_thresholds + temperature_events,
        use_container_width=True
    )

st.divider()

with st.expander("View Telemetry Data"):
    st.dataframe(
        df.drop(columns=["Reading"]),
        hide_index=True
    )

csv = df.drop(columns=["Reading"]).to_csv(
    index=False
).encode("utf-8")

st.download_button(
    label="Download Telemetry CSV",
    data=csv,
    file_name="satellite_telemetry.csv",
    mime="text/csv"
)

st.caption(
    "Blue: Battery | Orange: Temperature | "
    "Red dashed lines: Critical thresholds | "
    "Green dots: Emergency interventions"
)

# ====================================================================
# MISSION EVENT ANALYSIS, FILTERS AND EXPORT
# ====================================================================

st.header("Mission Control Event Console")

st.caption(
    "SAT-01 | Mission event history | UTC"
)

mission_events = st.session_state.mission_log.get_events()

mission_statistics = (
    st.session_state.mission_log.get_statistics()
)

stat_col1, stat_col2, stat_col3 = st.columns(3)

stat_col1.metric(
    "Total Events",
    len(mission_events)
)

stat_col2.metric(
    "Warnings",
    mission_statistics["WARNING"]
)

stat_col3.metric(
    "Critical Events",
    mission_statistics["CRITICAL"]
)

stat_col4, stat_col5, stat_col6 = st.columns(3)

stat_col4.metric(
    "Information",
    mission_statistics["INFO"]
)

stat_col5.metric(
    "Interventions",
    mission_statistics["ACTION"]
)

stat_col6.metric(
    "Recoveries",
    mission_statistics["SUCCESS"]
)

filter_col1, filter_col2 = st.columns(2)

with filter_col1:
    severity_filter = st.selectbox(
        "Filter by Severity",
        options=["All"] + list(MissionLog.SEVERITIES),
        key="mission_severity_filter"
    )

with filter_col2:
    search_query = st.text_input(
        "Search Mission Events",
        placeholder="e.g. temperature, battery, safe mode",
        key="mission_search"
    )

# Apply the severity filter before searching message text.
if severity_filter == "All":
    filtered_events = mission_events

else:
    filtered_events = (
        st.session_state.mission_log
        .get_events_by_severity(severity_filter)
    )

if search_query.strip():

    matching_events = []

    for event in filtered_events:

        if search_query.strip().lower() in event["Message"].lower():
            matching_events.append(event)

    filtered_events = matching_events

if filtered_events:

    render_mission_console(filtered_events)

else:
    st.info("No matching mission events.")

st.caption(
    f"Showing {len(filtered_events)} of "
    f"{len(mission_events)} recorded events | Newest first"
)

if mission_events:

    mission_df = pd.DataFrame(mission_events)

    mission_csv = mission_df.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(
        label="Download Mission Event Log",
        data=mission_csv,
        file_name="mission_event_log.csv",
        mime="text/csv",
        key="mission_log_download",
        on_click="ignore"
    )

    with st.expander("View Raw Mission Event Data"):
        st.dataframe(
            mission_df,
            hide_index=True
        )

st.divider()

# ====================================================================
# LIVE ISS TRACKING CONTROLS
# ====================================================================

st.header("Live ISS Orbital Tracking")

st.caption(
    "Real-world orbital data provided by Where The ISS At? "
    "Independent of simulated satellite health data."
)

refresh_col1, refresh_col2 = st.columns(2)

with refresh_col1:
    auto_refresh = st.toggle(
        "Enable Automatic ISS Tracking",
        value=False
    )

with refresh_col2:
    refresh_interval = st.selectbox(
        "Refresh Interval",
        options=[5, 10, 15, 30, 60],
        index=1,
        format_func=lambda seconds: f"{seconds} seconds",
        disabled=not auto_refresh
    )

# ====================================================================
# INDEPENDENTLY REFRESHING ISS DISPLAY
# ====================================================================

@st.fragment(
    run_every=refresh_interval if auto_refresh else None
)
def display_iss_tracker():

    """Refresh and render orbital metrics, geographic trail, history and CSV export."""
    manual_refresh = st.button("Refresh Orbital Data")

    if manual_refresh or auto_refresh:
        with st.spinner("Retrieving ISS orbital data..."):
            refresh_iss_data()

    iss_data = st.session_state.iss_data

    connection_status = st.session_state.iss_connection_status

    if connection_status == "Connected":
        st.success("ISS API Connected")

    elif connection_status == "Disconnected":

        if iss_data is not None:
            st.warning(
                "ISS API Disconnected. Displaying last known orbital data."
            )

        else:
            st.error(
                "Unable to retrieve ISS orbital data. Please try again."
            )

    else:
        st.info("ISS API awaiting connection.")

    if iss_data is not None:

        orbital_col1, orbital_col2, orbital_col3, orbital_col4 = st.columns(4)

        orbital_col1.metric(
            "Altitude",
            f"{iss_data['altitude']:.2f} km"
        )

        orbital_col2.metric(
            "Orbital Velocity",
            f"{iss_data['velocity']:,.2f} km/h"
        )

        orbital_col3.metric(
            "Latitude",
            f"{iss_data['latitude']:.4f}°"
        )

        orbital_col4.metric(
            "Longitude",
            f"{iss_data['longitude']:.4f}°"
        )

        info_col1, info_col2, info_col3 = st.columns(3)

        info_col1.metric(
            "Visibility",
            iss_data["visibility"].title()
        )

        info_col2.metric(
            "Ground Footprint",
            f"{iss_data['footprint']:,.2f} km"
        )

        info_col3.metric(
            "NORAD Satellite ID",
            str(iss_data["id"])
        )

        last_updated = datetime.fromtimestamp(
            iss_data["timestamp"],
            tz=timezone.utc
        )

        st.caption(
            f"Last updated: {last_updated.strftime('%Y-%m-%d | %H:%M:%S UTC')}"
        )

        st.subheader("ISS Geographic Position")

        if connection_status == "Disconnected":
            st.caption("Showing last known ISS position. Data may be outdated.")

        map_data = pd.DataFrame({
            "latitude": [iss_data["latitude"]],
            "longitude": [iss_data["longitude"]],
            "name": ["International Space Station"],
            "altitude": [iss_data["altitude"]],
            "velocity": [iss_data["velocity"]]
        })

        view_state = pdk.ViewState(
            latitude=iss_data["latitude"],
            longitude=iss_data["longitude"],
            zoom=2.5,
            pitch=0,
            bearing=0
        )

        iss_layer = pdk.Layer(
            "ScatterplotLayer",
            data=map_data,
            get_position="[longitude, latitude]",
            get_color=[0, 200, 255, 220],
            get_radius=100000,
            radius_min_pixels=7,
            pickable=True
        )

        history_df = pd.DataFrame(
            st.session_state.iss_history
        )

        orbital_paths = []
        current_path = []

        # Split paths at the antimeridian to avoid drawing a line across the entire map.
        for _, position in history_df.iterrows():

            longitude = position["longitude"]
            latitude = position["latitude"]

            if current_path:
                previous_longitude = current_path[-1][0]

                if abs(longitude - previous_longitude) > 180:
                    if len(current_path) >= 2:
                        orbital_paths.append(current_path)

                    current_path = []

            current_path.append([longitude, latitude])

        if len(current_path) >= 2:
            orbital_paths.append(current_path)

        trail_data = pd.DataFrame({
            "path": orbital_paths
        })

        trail_layer = pdk.Layer(
            "PathLayer",
            data=trail_data,
            get_path="path",
            get_color=[0, 200, 255, 160],
            get_width=3,
            width_units="pixels",
            pickable=False
        )

        tooltip = {
            "html": (
                "<b>{name}</b><br>"
                "Latitude: {latitude}°<br>"
                "Longitude: {longitude}°<br>"
                "Altitude: {altitude} km<br>"
                "Velocity: {velocity} km/h"
            ),
            "style": {
                "backgroundColor": "#111827",
                "color": "white"
            }
        }

        iss_map = pdk.Deck(
            layers=[trail_layer, iss_layer],
            initial_view_state=view_state,
            map_style="dark",
            tooltip=tooltip
        )

        st.pydeck_chart(iss_map)

        # Tracking duration uses real API timestamps, not simulated mission time.
        history_count = len(st.session_state.iss_history)

        tracking_duration = 0

        if history_count > 1:
            first_timestamp = st.session_state.iss_history[0]["timestamp"]
            last_timestamp = st.session_state.iss_history[-1]["timestamp"]

            tracking_duration = last_timestamp - first_timestamp

        history_col1, history_col2, history_col3 = st.columns(3)

        history_col1.metric(
            "Recorded Positions",
            f"{history_count}/500"
        )

        history_col2.metric(
            "Tracking Duration",
            f"{tracking_duration / 60:.2f} min"
        )

        history_col3.metric(
            "History Capacity",
            f"{history_count / 500 * 100:.1f}%"
        )

        st.progress(history_count / 500)

        st.button(
            "Clear Orbital History",
            on_click=clear_iss_history,
            disabled=history_count == 0
        )

        if st.session_state.iss_history:

            orbital_df = pd.DataFrame(
                st.session_state.iss_history
            )

            orbital_df["timestamp"] = pd.to_datetime(
                orbital_df["timestamp"],
                unit="s",
                utc=True
            )

            with st.expander("View Orbital History"):
                st.dataframe(
                    orbital_df,
                    hide_index=True
                )

            orbital_csv = orbital_df.to_csv(
                index=False
            ).encode("utf-8")

            st.download_button(
                label="Download Orbital History CSV",
                data=orbital_csv,
                file_name="iss_orbital_history.csv",
                mime="text/csv",
                key="orbital_csv_download",
                on_click="ignore"
            )

        with st.expander("View Raw API Response"):
            st.json(iss_data)

    elif connection_status == "Not Connected":
        st.info("Press Refresh Orbital Data to retrieve ISS information.")


display_iss_tracker()
