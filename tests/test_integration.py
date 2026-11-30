import csv
from unittest.mock import Mock
from satellite import Satellite
from mission_log import MissionLog
from api import get_iss_data
from telemetry import initialize_log, log_telemetry


def test_api_satellite_integration(monkeypatch):

    data = {
        "latitude": 45.5,
        "longitude": -100.2,
        "altitude": 420.5,
        "velocity": 27500.0,
        "visibility": "daylight",
        "footprint": 4500.0,
        "id": 25544,
        "timestamp": 1796000000
    }

    response = Mock()
    response.json.return_value = data

    monkeypatch.setattr(
        "api.requests.get",
        Mock(return_value=response)
    )

    satellite = Satellite("SAT-01")

    satellite.update_orbital_data(get_iss_data())

    assert satellite.latitude == 45.5
    assert satellite.longitude == -100.2
    assert satellite.altitude == 420.5
    assert satellite.velocity == 27500.0
    assert satellite.visibility == "daylight"


def test_api_failure_preserves_satellite_data():

    satellite = Satellite("SAT-01")
    satellite.latitude = 45.5

    satellite.update_orbital_data(None)

    assert satellite.latitude == 45.5


def test_telemetry_file_creation(tmp_path, monkeypatch):

    file_path = tmp_path / "telemetry.csv"

    monkeypatch.setattr("telemetry.FILENAME", file_path)

    initialize_log()

    assert file_path.exists()

    with open(file_path, newline="") as file:
        rows = list(csv.reader(file))

    assert len(rows) == 1
    assert len(rows[0]) == 11
    assert rows[0][0] == "Satellite"


def test_satellite_telemetry_integration(tmp_path, monkeypatch):

    file_path = tmp_path / "telemetry.csv"

    monkeypatch.setattr("telemetry.FILENAME", file_path)

    satellite = Satellite("SAT-01")

    initialize_log()
    log_telemetry(satellite)

    satellite.advance_time()

    log_telemetry(satellite)

    with open(file_path, newline="") as file:
        rows = list(csv.DictReader(file))

    assert len(rows) == 2
    assert rows[0]["Satellite"] == "SAT-01"
    assert int(rows[0]["Elapsed Time"]) == 0
    assert int(rows[1]["Elapsed Time"]) == 10

    assert float(rows[1]["Battery"]) == satellite.battery
    assert float(rows[1]["Temperature"]) == satellite.temperature
    assert rows[1]["Mode"] == satellite.mode


def test_satellite_mission_log_integration():

    satellite = Satellite("SAT-01")
    log = MissionLog()

    satellite.temperature = 65
    satellite.check_health()

    log.log_event(
        satellite.elapsed_time,
        "WARNING",
        f"Satellite entered {satellite.mode}."
    )

    satellite.emergency_cooling()

    log.log_event(
        satellite.elapsed_time,
        "ACTION",
        "Emergency cooling activated."
    )

    log.log_event(
        satellite.elapsed_time,
        "SUCCESS",
        f"Satellite entered {satellite.mode}."
    )

    events = log.get_events()

    assert satellite.mode == "NORMAL"
    assert len(events) == 3

    assert events[0]["Severity"] == "WARNING"
    assert events[1]["Severity"] == "ACTION"
    assert events[2]["Severity"] == "SUCCESS"

    assert events[2]["Message"] == "Satellite entered NORMAL."