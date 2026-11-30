import pytest
from datetime import datetime, timezone
from mission_log import MissionLog


def test_mission_log_initialization():

    log = MissionLog()

    assert log.get_events() == []


def test_event_recording():

    log = MissionLog()

    log.log_event(0, "INFO", "Mission initialized.")

    events = log.get_events()

    assert len(events) == 1
    assert events[0]["Severity"] == "INFO"
    assert events[0]["Message"] == "Mission initialized."
    assert events[0]["Mission Time"] == 0


def test_multiple_events():

    log = MissionLog()

    log.log_event(0, "INFO", "Mission initialized.")
    log.log_event(10, "WARNING", "Low battery.")
    log.log_event(10, "ACTION", "Reserve power activated.")

    assert len(log.get_events()) == 3


def test_invalid_severity():

    log = MissionLog()

    with pytest.raises(ValueError):
        log.log_event(0, "INVALID", "Invalid event.")


def test_timestamp_format():

    log = MissionLog()

    log.log_event(0, "INFO", "Mission initialized.")

    timestamp = log.get_events()[0]["Timestamp"]

    parsed_timestamp = datetime.fromisoformat(timestamp)

    assert parsed_timestamp.tzinfo == timezone.utc


def test_severity_filtering():

    log = MissionLog()

    log.log_event(0, "INFO", "Mission initialized.")
    log.log_event(10, "WARNING", "Low battery.")
    log.log_event(20, "WARNING", "High temperature.")
    log.log_event(20, "SUCCESS", "Fault resolved.")

    warnings = log.get_events_by_severity("WARNING")

    assert len(warnings) == 2

    for event in warnings:
        assert event["Severity"] == "WARNING"


def test_empty_severity_filter():

    log = MissionLog()

    log.log_event(0, "INFO", "Mission initialized.")

    assert log.get_events_by_severity("CRITICAL") == []


def test_event_statistics():

    log = MissionLog()

    log.log_event(0, "INFO", "Mission initialized.")
    log.log_event(10, "WARNING", "Low battery.")
    log.log_event(20, "WARNING", "High temperature.")
    log.log_event(20, "ACTION", "Emergency cooling.")
    log.log_event(20, "SUCCESS", "Fault resolved.")

    statistics = log.get_statistics()

    assert statistics["INFO"] == 1
    assert statistics["WARNING"] == 2
    assert statistics["CRITICAL"] == 0
    assert statistics["ACTION"] == 1
    assert statistics["SUCCESS"] == 1


def test_clear_events():

    log = MissionLog()

    log.log_event(0, "INFO", "Mission initialized.")
    log.log_event(10, "WARNING", "Low battery.")

    log.clear_events()

    assert log.get_events() == []
    assert sum(log.get_statistics().values()) == 0


def test_event_order():

    log = MissionLog()

    log.log_event(0, "INFO", "First event.")
    log.log_event(10, "WARNING", "Second event.")
    log.log_event(20, "SUCCESS", "Third event.")

    events = log.get_events()

    assert events[0]["Message"] == "First event."
    assert events[1]["Message"] == "Second event."
    assert events[2]["Message"] == "Third event."


def test_event_list_independence():

    log = MissionLog()

    log.log_event(0, "INFO", "Mission initialized.")

    events = log.get_events()
    events.clear()

    assert len(log.get_events()) == 1