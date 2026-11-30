import pytest
from satellite import Satellite

def test_emergency_cooling():

    satellite = Satellite("SAT-01")
    satellite.temperature = 65
    satellite.battery = 100

    satellite.check_health()
    satellite.emergency_cooling()

    assert satellite.temperature == 55
    assert satellite.battery == 90
    assert satellite.mode == "NORMAL"

def test_emergency_heating():

    satellite = Satellite("SAT-01")
    satellite.temperature = -25
    satellite.battery = 100

    satellite.check_health()
    satellite.emergency_heating()

    assert satellite.temperature == -15
    assert satellite.battery == 90
    assert satellite.mode == "NORMAL"

def test_cooling_insufficient_battery():

    satellite = Satellite("SAT-01")
    satellite.temperature = 65
    satellite.battery = 5

    satellite.check_health()
    satellite.emergency_cooling()

    assert satellite.temperature == 65
    assert satellite.battery == 5


def test_heating_insufficient_battery():

    satellite = Satellite("SAT-01")
    satellite.temperature = -25
    satellite.battery = 5

    satellite.check_health()
    satellite.emergency_heating()

    assert satellite.temperature == -25
    assert satellite.battery == 5

def test_reserve_battery_activation():

    satellite = Satellite("SAT-01")
    satellite.battery = 15

    satellite.check_health()
    satellite.emergency_power()

    assert satellite.battery == 35
    assert satellite.reserve_available is False
    assert satellite.mode == "NORMAL"


def test_reserve_battery_single_use():

    satellite = Satellite("SAT-01")
    satellite.battery = 15

    satellite.check_health()
    satellite.emergency_power()

    assert satellite.battery == 35

    satellite.battery = 10
    satellite.check_health()

    satellite.emergency_power()

    assert satellite.battery == 10
    assert satellite.reserve_available is False

def test_emergency_action_creates_new_fault():

    satellite = Satellite("SAT-01")
    satellite.battery = 25
    satellite.temperature = -25

    satellite.check_health()
    satellite.emergency_heating()

    assert satellite.battery == 15
    assert satellite.temperature == -15

    assert "LOW BATTERY" in satellite.get_faults()
    assert "LOW TEMPERATURE" not in satellite.get_faults()

    assert satellite.mode == "SAFE MODE"

def test_safe_mode_countdown():

    satellite = Satellite("SAT-01")
    satellite.temperature = -30
    satellite.sunlight = False

    satellite.advance_time()

    assert satellite.mode == "SAFE MODE"
    assert satellite.safe_mode_time == 0

    satellite.advance_time()

    assert satellite.safe_mode_time == 10

    satellite.advance_time()

    assert satellite.safe_mode_time == 20
    assert satellite.destroyed is False

def test_critical_failure():

    satellite = Satellite("SAT-01")
    satellite.temperature = -30
    satellite.sunlight = False

    satellite.advance_time()

    for i in range(3):
        satellite.advance_time()

    assert satellite.safe_mode_time == 30
    assert satellite.destroyed is True
    assert satellite.mode == "DESTROYED"
    assert satellite.elapsed_time == 40

def test_countdown_reset_after_recovery():

    satellite = Satellite("SAT-01")
    satellite.temperature = 65

    satellite.check_health()

    satellite.safe_mode_time = 20

    satellite.emergency_cooling()

    assert satellite.temperature == 55
    assert satellite.mode == "NORMAL"
    assert satellite.safe_mode_time == 0
    assert satellite.destroyed is False

def test_destroyed_satellite_cannot_advance():

    satellite = Satellite("SAT-01")
    satellite.temperature = -30
    satellite.sunlight = False

    for i in range(4):
        satellite.advance_time()

    assert satellite.destroyed is True

    previous_time = satellite.elapsed_time
    previous_battery = satellite.battery
    previous_temperature = satellite.temperature

    satellite.advance_time()

    assert satellite.elapsed_time == previous_time
    assert satellite.battery == previous_battery
    assert satellite.temperature == previous_temperature
    assert satellite.mode == "DESTROYED"