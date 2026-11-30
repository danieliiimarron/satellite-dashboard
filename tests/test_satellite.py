import pytest
from satellite import Satellite

def test_satellite_initialization():

    satellite = Satellite("SAT-01")

    assert satellite.name == "SAT-01"
    assert satellite.battery == 100
    assert satellite.temperature == 25
    assert satellite.sunlight is True
    assert satellite.mode == "NORMAL"
    assert satellite.elapsed_time == 0
    assert satellite.safe_mode_time == 0
    assert satellite.destroyed is False
    assert satellite.reserve_available is True

def test_battery_charging():

    satellite = Satellite("SAT-01")
    satellite.battery = 50
    satellite.sunlight = True

    satellite.update_battery()

    assert satellite.battery > 50


def test_battery_discharging():

    satellite = Satellite("SAT-01")
    satellite.battery = 50
    satellite.sunlight = False

    satellite.update_battery()

    assert satellite.battery < 50

def test_battery_upper_limit():

    satellite = Satellite("SAT-01")
    satellite.battery = 99
    satellite.sunlight = True

    satellite.update_battery()

    assert satellite.battery == 100


def test_battery_lower_limit():

    satellite = Satellite("SAT-01")
    satellite.battery = 1
    satellite.sunlight = False

    satellite.update_battery()

    assert satellite.battery == 0

def test_temperature_increases_in_sunlight():

    satellite = Satellite("SAT-01")
    satellite.temperature = 25
    satellite.sunlight = True

    satellite.update_temperature()

    assert satellite.temperature > 25


def test_temperature_decreases_in_eclipse():

    satellite = Satellite("SAT-01")
    satellite.temperature = 25
    satellite.sunlight = False

    satellite.update_temperature()

    assert satellite.temperature < 25

def test_exact_battery_charging(monkeypatch):

    satellite = Satellite("SAT-01")
    satellite.battery = 50
    satellite.sunlight = True

    monkeypatch.setattr(
        "satellite.random.uniform",
        lambda a, b: 10
    )

    satellite.update_battery()

    assert satellite.battery == 60

def test_no_faults():

    satellite = Satellite("SAT-01")

    assert satellite.get_faults() == []


def test_low_battery_fault():

    satellite = Satellite("SAT-01")
    satellite.battery = 20

    assert "LOW BATTERY" in satellite.get_faults()


def test_high_temperature_fault():

    satellite = Satellite("SAT-01")
    satellite.temperature = 60

    assert "HIGH TEMPERATURE" in satellite.get_faults()


def test_low_temperature_fault():

    satellite = Satellite("SAT-01")
    satellite.temperature = -20

    assert "LOW TEMPERATURE" in satellite.get_faults()

def test_multiple_faults():

    satellite = Satellite("SAT-01")
    satellite.battery = 15
    satellite.temperature = -25

    faults = satellite.get_faults()

    assert "LOW BATTERY" in faults
    assert "LOW TEMPERATURE" in faults
    assert len(faults) == 2

def test_safe_mode_activation():

    satellite = Satellite("SAT-01")
    satellite.battery = 15

    satellite.check_health()

    assert satellite.mode == "SAFE MODE"


def test_normal_mode_restoration():

    satellite = Satellite("SAT-01")
    satellite.battery = 15

    satellite.check_health()

    assert satellite.mode == "SAFE MODE"

    satellite.battery = 50

    satellite.check_health()

    assert satellite.mode == "NORMAL"

def test_mission_time_advancement():

    satellite = Satellite("SAT-01")

    satellite.advance_time()

    assert satellite.elapsed_time == 10

    satellite.advance_time()

    assert satellite.elapsed_time == 20