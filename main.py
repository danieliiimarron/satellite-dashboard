# ====================================================================
# CLI DEPENDENCIES
# ====================================================================

from satellite import Satellite
from api import get_iss_data
from telemetry import initialize_log, log_telemetry

def main():
    """Run a six-step terminal simulation and save initial and subsequent telemetry snapshots."""
    satellite1 = Satellite("SAT-01")

    data = get_iss_data()
    satellite1.update_orbital_data(data)

    print()
    satellite1.display_orbital_data()
    print()

    initialize_log()

    satellite1.display_status()
    log_telemetry(satellite1)

    for i in range(6):
        if i < 3:
            satellite1.sunlight = False
        else:
            satellite1.sunlight = True

        satellite1.advance_time()
        print()
        satellite1.display_status()

        log_telemetry(satellite1)

if __name__ == "__main__":
    main()
