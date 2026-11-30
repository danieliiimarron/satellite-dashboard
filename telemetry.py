# ====================================================================
# CSV STORAGE CONFIGURATION
# ====================================================================

import csv

FILENAME = "telemetry.csv"

def initialize_log():
    """Create or overwrite the CLI telemetry CSV with its column headers."""
    with open(FILENAME, "w", newline="") as file:
        writer = csv.writer(file)

        writer.writerow([
            "Satellite",
            "Elapsed Time",
            "Battery",
            "Temperature",
            "Sunlight",
            "Mode",
            "Latitude",
            "Longitude",
            "Altitude",
            "Velocity",
            "Visibility"
        ])

def log_telemetry(satellite):
    """Append one snapshot of the satellite to the CLI telemetry CSV."""
    with open(FILENAME, "a", newline="") as file:
        writer = csv.writer(file)

        writer.writerow([
            satellite.name,
            satellite.elapsed_time,
            satellite.battery,
            satellite.temperature,
            satellite.sunlight,
            satellite.mode,
            satellite.latitude,
            satellite.longitude,
            satellite.altitude,
            satellite.velocity,
            satellite.visibility
        ])
