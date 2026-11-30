# Satellite Health Monitor — Development Log

A chronological record of development milestones, engineering decisions,
technical challenges, and lessons learned throughout the project.

All timestamps are recorded in Central Standard Time (CST, UTC-6).

---

## 2026-11-29 | 19:53 CST | Emergency Management and Stochastic Simulation

### Features implemented
- Introduced randomized battery charging, discharging and temperature fluctuations.
- Implemented temperature-dependent battery performance penalties.
- Centralized critical operating thresholds using class constants.
- Implemented high-temperature, low-temperature and low-battery fault detection.
- Added a 30-minute critical failure countdown.
- Implemented emergency cooling, heating and single-use reserve battery systems.
- Added emergency warning and confirmation dialogs.
- Integrated an emergency siren with 10 minutes remaining before critical failure.
- Implemented an animated explosion Easter egg with sound effects and screen shake.
- Improved simulation reset and animation cleanup.

### Problems encountered and resolved
- Infinite recursion within the emergency recovery method.
- Inconsistent low-temperature fault thresholds.
- Unbalanced battery consumption and temperature changes.
- Incorrect safe mode countdown initialization.
- Streamlit checkbox session state conflicts.
- Persistent explosion overlays following simulation resets.

### Concepts learned
- Stochastic simulation using `random.uniform()`.
- Class constants and centralized configuration.
- State management using Streamlit session state.
- Callback functions.
- Fault detection and recovery logic.
- JavaScript integration with Python-based web applications.
- Debugging recursion and component lifecycle issues.

### Next objectives
- Implement live battery and temperature graphs.
- Integrate live ISS orbital data into the dashboard.
- Implement telemetry and mission event history.
- Add automated testing and finalize project documentation.

---

## 2026-11-29 | 21:33 CST | Telemetry Visualization and Data Export

### Features implemented
- Persistent mission telemetry history using Streamlit session state.
- Structured telemetry processing using Pandas DataFrames.
- Interactive battery and temperature graphs using Altair.
- Side-by-side graph layout.
- Dynamic critical threshold lines using satellite class constants.
- Emergency intervention tracking and visual event markers.
- Chronological ordering of readings with identical mission timestamps.
- Collapsible historical telemetry table.
- Downloadable CSV mission data.
- Automatic telemetry history reset when starting a new mission.

### Concepts learned
- Lists of dictionaries.
- Pandas DataFrames and data filtering.
- Default function parameters.
- Variable scope and initialization order.
- Layered data visualization.
- CSV serialization and data export.
- Separation of simulation logic and data presentation.

### Next objectives
- Integrate live ISS orbital data into the dashboard.
- Implement interactive geographic visualization.
- Implement API error handling and automatic refresh.
- Develop a dedicated mission event log.