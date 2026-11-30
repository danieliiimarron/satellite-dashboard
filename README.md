# Satellite Health Monitoring Simulator

A Python-based educational spacecraft simulation that models
satellite health, power management, thermal behaviour, and
autonomous fault detection while integrating live orbital data
from the International Space Station (ISS).

## Project Overview

This project simulates the onboard health monitoring systems
of a small satellite. It models changing environmental
conditions, monitors critical spacecraft parameters, and
automatically adjusts operating modes when abnormal
conditions are detected.

The project combines computer engineering, software development,
spacecraft systems, and engineering data analysis.

## Implemented Features

- Battery charging and discharging simulation
- Solar exposure and eclipse simulation
- Internal temperature simulation
- Autonomous safe mode activation
- Battery and temperature fault detection
- Reduced power consumption during safe mode
- Automatic recovery from safe mode
- Live ISS orbital data integration through a REST API
- API connection error handling
- CSV telemetry logging

## Planned Features

- Interactive mission control dashboard
- Battery and temperature history visualization
- ISS geographic location tracking
- Interactive simulation controls
- Automated testing and validation

## Technologies

- Python
- Object-oriented programming (OOP)
- Requests
- REST API and JSON
- CSV data processing
- Git and GitHub
- Visual Studio Code
- Streamlit (planned)

## System Architecture

The application uses a modular architecture that separates
spacecraft simulation, external data retrieval, telemetry
logging, and program execution.

| File | Responsibility |
| --- | --- |
| `main.py` | Program execution and simulation control |
| `satellite.py` | Satellite behaviour and health monitoring |
| `api.py` | ISS orbital data retrieval and error handling |
| `telemetry.py` | CSV telemetry recording |
| `requirements.txt` | Project dependencies |

## Fault Detection

The simulated satellite automatically enters safe mode
when any of the following conditions are detected:

| Fault | Threshold |
| --- | --- |
| Low battery | <= 20% |
| Overheating | >= 60 degrees Celsius |
| Excessive cooling | <= -20 degrees Celsius |

During safe mode, battery consumption in eclipse is reduced
from 8 to 2 percentage points per simulation step.

The satellite returns to normal operation once all monitored
parameters return to acceptable operating conditions.

## External Data Source

Orbital information is retrieved from the Where The ISS At?
REST API.

https://wheretheiss.at/

Retrieved measurements include:

- Latitude
- Longitude
- Altitude
- Orbital velocity
- Visibility classification

The application retrieves an ISS orbital snapshot independently
of the simulated spacecraft health measurements.

## Installation and Usage

Clone the repository:

```bash
git clone https://github.com/danieliimarron/satellite-health-monitor.git
cd satellite-health-monitor
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate the virtual environment (Windows PowerShell):

```powershell
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

Run the simulator:

```bash
python main.py
```

The simulation automatically generates a `telemetry.csv`
file containing recorded spacecraft measurements.

## Simulation Limitations

This project is an educational engineering simulation,
not flight-certified spacecraft software.

Battery consumption, temperature changes, orbital sunlight
cycles, and fault thresholds are simplified assumptions.

ISS orbital information is externally retrieved, while
battery levels, internal temperatures, and operating modes
are simulated.

The simulation clock is independent of real orbital time.
Orbital measurements currently represent a single snapshot
rather than continuous historical ISS tracking.

## Project Status

In active development.

Core simulation, autonomous fault detection, API integration,
and telemetry logging have been implemented. Development
of the graphical mission control dashboard is next.

## Development Roadmap

- [x] Project initialization and version control
- [x] Satellite class and object-oriented architecture
- [x] Battery and solar power simulation
- [x] Thermal simulation
- [x] Autonomous safe mode and fault detection
- [x] Live ISS API integration
- [x] Telemetry and CSV logging
- [ ] Interactive mission control dashboard
- [ ] Automated testing and validation
- [ ] Final documentation and demonstration
