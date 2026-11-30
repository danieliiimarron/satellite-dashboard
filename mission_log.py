
from datetime import datetime, timezone


class MissionLog:

    SEVERITIES = (
        "INFO",
        "WARNING",
        "CRITICAL",
        "ACTION",
        "SUCCESS"
    )

    SEVERITY_COLORS = {
        "INFO": "#60A5FA",
        "WARNING": "#FBBF24",
        "CRITICAL": "#F87171",
        "ACTION": "#FFA500",
        "SUCCESS": "#4ADE80"
    }

    def __init__(self):
        self.events = []

    def log_event(self, mission_time, severity, message):

        if severity not in self.SEVERITIES:
            raise ValueError(f"Invalid severity: {severity}")

        event = {
            "Timestamp": datetime.now(timezone.utc).isoformat(
                timespec="seconds"
            ),
            "Mission Time": mission_time,
            "Severity": severity,
            "Message": message
        }

        self.events.append(event)

    def get_events(self):
        return self.events.copy()

    def get_events_by_severity(self, severity):
        filtered_events = []

        for event in self.events:
            if event["Severity"] == severity:
                filtered_events.append(event.copy())

        return filtered_events

    def clear_events(self):
        self.events.clear()

    def get_statistics(self):
        statistics = {}

        for severity in self.SEVERITIES:
            statistics[severity] = 0

        for event in self.events:
            severity = event["Severity"]
            statistics[severity] += 1

        return statistics


if __name__ == "__main__":

    log = MissionLog()

    log.log_event(0, "INFO", "Mission initialized.")
    log.log_event(120, "WARNING", "Safe mode activated.")
    log.log_event(140, "CRITICAL", "Critical failure imminent.")
    log.log_event(140, "ACTION", "Emergency heating activated.")
    log.log_event(140, "SUCCESS", "Normal operation restored.")

    for event in log.get_events():
        print(event)

    print()
    print("Statistics:")
    print(log.get_statistics())
