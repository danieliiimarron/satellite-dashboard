
# Satellite Health Monitor

![Python](https://img.shields.io/badge/Python-3.13-blue)
![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-red)
![Testing](https://img.shields.io/badge/Testing-pytest-green)
![Automated Tests](https://img.shields.io/badge/Automated_Tests-51-brightgreen)
[![Automated Software Tests](https://github.com/danieliiimarron/satellite-health-monitor/actions/workflows/tests.yml/badge.svg)](https://github.com/danieliiimarron/satellite-health-monitor/actions/workflows/tests.yml)
![Core Module Coverage](https://img.shields.io/badge/Core_Module_Coverage-86%25-brightgreen)
[![Live Demo](https://img.shields.io/badge/Streamlit-Live_Demo-FF4B4B)](https://satellite-mission-control.streamlit.app/)

## Live Demo

[Launch Satellite Mission Control](https://satellite-mission-control.streamlit.app/)

The application is publicly hosted on Streamlit Community
Cloud and can be accessed directly through a web browser
without installing any software.

Note: The application may require a short startup period
after extended inactivity.

## Overview

Satellite Health Monitor is an interactive satellite mission
control simulator developed in Python.

The application simulates satellite battery consumption,
thermal behavior, fault detection, emergency recovery,
and critical mission failure. It also integrates real ISS
orbital data through an external REST API.

This project was developed as a personal computer engineering
project to explore software systems, fault management,
telemetry processing, and automated software verification.

> Satellite health conditions are simulated. ISS orbital
> information is retrieved from a real external API.

## Dashboard

![Mission Control Dashboard](screenshots/dashboard.png)

## Features

### Satellite Health Simulation

- Dynamic battery charging and discharging
- Simulated thermal behavior
- Sunlight and eclipse conditions
- Automatic health monitoring
- NORMAL, SAFE MODE, and DESTROYED operating states

### Emergency Management

- Automatic fault detection
- Emergency cooling and heating
- Single-use reserve power system
- Critical failure countdown
- Mission recovery and reset functionality

#### Automatic Fault Detection

![Safe Mode Alert](screenshots/safe-mode-alert.png)

#### Emergency Recovery Controls

![Emergency Management](screenshots/safe-mode.png)

### Telemetry Visualization

- Interactive battery and temperature charts
- Operational safety thresholds
- Emergency intervention markers
- Historical telemetry records
- CSV data export

![Telemetry Visualization](screenshots/telemetry.png)

### Mission Event Console

- Automatic fault and recovery event detection
- Timestamped mission events
- Five event severity levels
- Event filtering and searching
- Mission statistics and CSV export

![Mission Event Console](screenshots/mission-console.png)

### Live ISS Tracking

- Live orbital information from Where The ISS At
- Latitude and longitude tracking
- Altitude and orbital velocity
- Interactive geographic visualization
- Historical position tracking
- Automatic and manual data refresh
- API failure handling and caching

![ISS Tracking](screenshots/iss-tracker.png)

## System Architecture

```mermaid
flowchart TD
    API[External ISS API] --> A[api.py]
    A --> D[dashboard.py]
    D <--> S[satellite.py]
    D <--> M[mission_log.py]
    D <--> H[Session State and History]
    H --> V[Charts and CSV Export]
    S <--> C[main.py]
    A --> C
    C --> T[telemetry.py]
    T --> F[CSV File]
    P[Pytest] --> S
    P --> M
    P --> A
    P --> T
    G[GitHub Actions] --> P
```

## Satellite Operating States

```mermaid
stateDiagram-v2
    [*] --> NORMAL
    NORMAL --> SAFE_MODE: Fault detected
    SAFE_MODE --> NORMAL: All faults resolved
    SAFE_MODE --> DESTROYED: Failure timer expires
    DESTROYED --> NORMAL: Mission reset
```

The satellite automatically enters safe mode when an
operational safety threshold is reached or exceeded.
Emergency interventions can restore normal operation
before the failure timer expires.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Simulation and application logic |
| Streamlit | Interactive dashboard |
| Pandas | Telemetry and event data processing |
| Altair | Interactive telemetry visualization |
| PyDeck | Geographic ISS visualization |
| Requests | REST API communication |
| Pytest | Automated software testing |
| Pytest-cov | Code coverage analysis |
| GitHub Actions | Continuous integration |
| Git | Version control |

## Project Structure

```text
satellite-health-monitor/
├── .github/
│   └── workflows/
│       └── tests.yml
├── assets/
│   └── CREDITS.md
├── screenshots/
│   ├── dashboard.png
│   ├── safe-mode-alert.png
│   ├── safe-mode.png
│   ├── telemetry.png
│   ├── mission-console.png
│   └── iss-tracker.png
├── tests/
│   ├── test_satellite.py
│   ├── test_emergency.py
│   ├── test_mission_log.py
│   ├── test_api.py
│   └── test_integration.py
├── satellite.py
├── api.py
├── telemetry.py
├── mission_log.py
├── main.py
├── dashboard.py
├── pytest.ini
├── requirements.txt
├── DEVLOG.md
├── README.md
└── .gitignore
```

## Module Responsibilities

| Module | Responsibility |
|---|---|
| satellite.py | Satellite simulation and health management |
| api.py | External API communication and validation |
| telemetry.py | CSV telemetry recording |
| mission_log.py | Mission event storage and filtering |
| main.py | Command-line simulation |
| dashboard.py | Interactive mission control interface |
| tests/ | Unit and integration testing |

## Installation

Clone this repository using the URL provided by GitHub's
Code button, then navigate into the project directory.

### Create a virtual environment

```bash
python -m venv .venv
```

### Activate the virtual environment

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Linux/macOS:

```bash
source .venv/bin/activate
```

### Install dependencies

```bash
python -m pip install -r requirements.txt
```

### Launch the dashboard

```bash
streamlit run dashboard.py
```

### Run the command-line simulation

```bash
python main.py
```

## Automated Testing

The project includes 51 automated tests covering:

- Satellite initialization and simulation behavior
- Battery and temperature boundary conditions
- Emergency recovery operations
- Safe mode and critical failure transitions
- Mission event logging and severity validation
- Mocked API responses and network failures
- Integration between core software modules

Run the complete testing suite:

```bash
python -m pytest
```

Generate a code coverage report:

```bash
python -m pytest --cov=satellite --cov=mission_log --cov=api --cov=telemetry --cov-report=term-missing --cov-report=html
```

GitHub Actions automatically executes the testing suite
when changes are pushed to the main branch or submitted
through a pull request.

### Testing Results

| Metric | Result |
|---|---:|
| Total automated tests | 51 |
| Passed | 51 |
| Failed | 0 |
| Core module statement coverage | 86% |

### Code Coverage by Module

| Module | Statements | Covered | Coverage |
|---|---:|---:|---:|
| api.py | 27 | 27 | 100% |
| mission_log.py | 41 | 30 | 73% |
| satellite.py | 117 | 101 | 86% |
| telemetry.py | 10 | 10 | 100% |
| **Total** | **195** | **168** | **86%** |

Results verified locally on November 29, 2026,
using Python 3.13.9 on Windows.

Coverage measures the four core software modules.
It does not include the Streamlit dashboard or
complete browser-level interface testing.


## Engineering Concepts

This project explores several software engineering concepts:

- Object-oriented programming
- State machines and state transitions
- Fault detection and recovery
- Stochastic simulation
- Event-driven programming
- REST API integration
- Exception handling and graceful degradation
- Data visualization and telemetry processing
- Unit and integration testing
- Mocking and test isolation
- Continuous integration

## Limitations

- Battery and thermal behavior use simplified randomized
  simulation models rather than physical spacecraft models.
- Mission time is simulated in discrete ten-minute steps.
- ISS orbital data is independent of simulated satellite health.
- External orbital information depends on API availability.
- Dashboard session history is not permanent storage.
- Automated tests focus on core software modules rather
  than complete browser-level interface testing.
- Optional media effects require local media assets.

This application is an educational engineering simulation,
not an operational spacecraft control system.

## Future Improvements

- Physically based battery and thermal models
- Multiple satellite simulation
- Persistent telemetry database
- Historical mission replay
- Automated anomaly detection
- Browser-level dashboard testing

## External Data and Credits

ISS orbital data is provided by:

[Where The ISS At](https://wheretheiss.at/)

Optional media asset attribution is documented in
[assets/CREDITS.md](assets/CREDITS.md).

## Development History

Project milestones, implementation decisions, and concepts
learned are documented in [DEVLOG.md](DEVLOG.md).

## Author

Daniel III Marron

Second-Year Computer Engineering Student  
University of Saskatchewan

Developed as an independent engineering portfolio project
to explore software engineering, satellite systems,
fault management, and automated testing.

### Connect

- [GitHub](https://github.com/danieliiimarron)
- [LinkedIn](https://www.linkedin.com/in/daniel-iii-marron/)