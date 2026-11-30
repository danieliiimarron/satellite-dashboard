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

## 2026-11-29 | 22:25 CST | Live ISS Orbital Tracking

### Features implemented
- Integrated real-world ISS orbital data using the Where The ISS At? API.
- Implemented live altitude, velocity, latitude, longitude, visibility and ground footprint metrics.
- Developed an interactive geographic visualization using PyDeck.
- Implemented API connection status indicators and error handling.
- Preserved last known orbital data during connection failures.
- Implemented configurable automatic refresh using Streamlit fragments.
- Introduced five-second API response caching.
- Implemented historical orbital position tracking and visualization.
- Added antimeridian handling to prevent incorrect orbital trail rendering.
- Implemented duplicate timestamp prevention.
- Introduced a rolling history capacity of 500 orbital readings.
- Added tracking duration and history capacity indicators.
- Implemented orbital history clearing and CSV export.
- Maintained separation between real-world orbital data and simulated satellite health data.

### Problems encountered and resolved
- Loss of API connectivity and unavailable orbital data.
- Undefined refresh variables and function initialization order.
- Incorrect indentation during fragment implementation.
- Potential rendering of single-point orbital paths.
- Missing emergency intervention labels in telemetry records.
- Unexpected API response formats.

### Concepts learned
- REST API integration and JSON response validation.
- HTTP error and exception handling.
- API response caching and time-to-live configuration.
- Independent component execution using Streamlit fragments.
- Geographic visualization using PyDeck layers.
- Antimeridian handling.
- Rolling data history and duplicate prevention.
- Unix timestamps and UTC conversion.
- Lambda functions.
- Fault-tolerant application design.

### Next objectives
- Implement a dedicated mission event logging system.
- Introduce event severity classifications.
- Track fault detection, emergency interventions and mission recovery.
- Implement automated unit and integration testing.
- Improve dashboard organization and prepare for deployment.

---

## 2026-11-29 | 22:48 CST | Mission Event Logging

### Features implemented
- Developed a dedicated MissionLog class for centralized mission event management.
- Implemented five event severity classifications: INFO, WARNING, CRITICAL, ACTION and SUCCESS.
- Recorded real-world UTC timestamps alongside simulated mission time.
- Integrated persistent mission event history using Streamlit session state.
- Implemented automatic fault detection and resolution tracking.
- Recorded satellite operating mode transitions.
- Implemented critical failure countdown and mission termination logging.
- Centralized simulation advancement and emergency intervention handling.
- Integrated emergency cooling, heating and reserve battery events.
- Developed a colour-coded, scrollable mission control event console.
- Implemented severity filtering and case-insensitive message searching.
- Added mission event statistics and CSV export.
- Added a collapsible raw mission event data table.

### Problems encountered and resolved
- Missing class definition and incorrect method indentation in mission_log.py.
- Incorrect critical threshold variable scope during safe mode operation.
- Raw HTML appearing in the mission event console.
- Potential duplicate event recording during Streamlit reruns.
- Repeated simulation and emergency intervention logic.

### Concepts learned
- Object-oriented programming and separation of concerns.
- State snapshots and state transition detection.
- Python sets and set difference operations.
- Finite-state machine event tracking.
- Centralized function design and code refactoring.
- HTML and CSS integration within Streamlit.
- HTML escaping and safe message rendering.
- Event classification, filtering and searching.
- UTC timestamp formatting and structured event logging.

### Next objectives
- Implement automated unit and integration tests.
- Verify satellite behaviour under boundary conditions.
- Test emergency recovery and critical failure scenarios.
- Test mission event logging and API error handling.
- Improve application organization, documentation and deployment readiness.

## 2026-11-29 | 23:06 CST | Automated Testing and Continuous Integration

### Implemented
- Configured pytest and pytest-cov.
- Developed 51 automated tests across five testing modules.
- Tested satellite battery and thermal simulation.
- Verified emergency recovery and critical failure mechanisms.
- Tested mission event logging and severity validation.
- Mocked ISS API responses and network failures.
- Implemented integration tests for core software modules.
- Generated terminal and HTML code coverage reports.
- Configured GitHub Actions for continuous integration.

### Concepts Learned
- Unit testing and integration testing
- Boundary testing
- Exception testing
- Test isolation
- Mocking and monkeypatching
- Pytest fixtures
- Code coverage
- Continuous integration
- YAML configuration

### Outcome
Established an automated software testing framework
for validating core system functionality and detecting
regressions during future development.

## 2026-11-29 | 23:33 CST | Code Documentation and Project Polish

### Implemented
- Added explanatory comments and function docstrings.
- Organized source code into clearly defined sections.
- Improved dashboard portability using pathlib.
- Added graceful fallback for missing media assets.
- Improved ISS geographic visualization.
- Clarified simulated and real-world data sources.
- Captured six dashboard screenshots.
- Created comprehensive GitHub project documentation.
- Added system architecture and state machine diagrams.
- Documented installation and testing procedures.
- Documented engineering concepts and system limitations.

### Concepts Learned
- Code documentation and maintainability
- Absolute and relative filesystem paths
- Graceful degradation
- Software portability
- Markdown documentation
- Mermaid diagrams
- System architecture
- Finite-state machines
- Continuous integration status badges

### Outcome
Prepared the project for public deployment and
professional portfolio presentation while improving
source code readability and maintainability.

### Final Software Testing Results

- Total automated tests: 51
- Passed: 51
- Failed: 0
- Core module statement coverage: 86%
- API module coverage: 100%
- Telemetry module coverage: 100%
- Mission logging module coverage: 73%
- Satellite simulation module coverage: 86%
- Local test execution time: 0.38 seconds

## 2026-11-29 | 23:53 CST | Public Deployment and Final Verification

### Implemented
- Deployed the application to Streamlit Community Cloud.
- Configured the cloud Python environment.
- Verified cross-platform application compatibility.
- Conducted public deployment acceptance testing.
- Added the live demonstration URL to project documentation.
- Updated GitHub repository description and topics.

### Concepts Learned
- Cloud computing
- Application deployment
- Continuous deployment
- Dependency management
- Cross-platform compatibility
- Acceptance testing
- Software release management

### Final Project Results
- 51 automated tests passing
- 86% core module statement coverage
- 100% API module coverage
- 100% telemetry module coverage
- Automated continuous integration
- Publicly accessible interactive dashboard
- Comprehensive source code documentation
- System architecture and state machine diagrams

### Outcome
Completed the initial release of Satellite Health Monitor,
an independent computer engineering portfolio project
combining simulation, fault management, telemetry,
external API integration, automated testing, and
cloud deployment.