# ====================================================================
# SIMULATION DEPENDENCIES
# ====================================================================

import random

# ====================================================================
# SATELLITE MODEL AND SAFETY THRESHOLDS
# ====================================================================

class Satellite:
    """Model simulated satellite health and store optional real ISS orbital readings."""
    LOW_BATTERY = 20.0
    HIGH_TEMP = 60.0
    LOW_TEMP = -20.0
    FAILURE_TIME = 30

    def __init__(self, name):
        """Initialize a fresh mission with healthy subsystems and an unused reserve battery."""
        self.name = name            # Satellite identifier
        self.battery = 100.0        # Remaining battery percentage
        self.temperature = 25.0     # Internal temperature, in Celsius
        self.sunlight = True        # Whether sunlight is available or not
        self.mode = "NORMAL"        # Current operating mode
        self.elapsed_time = 0       # Simulated mission time, in minutes

        self.latitude = None        # Latitude of the satellite
        self.longitude = None       # Longitude of the satellite
        self.altitude = None        # Altitude of the satellite, in kilometres
        self.velocity = None        # Velocity of the satellite, in kilometres per hour
        self.visibility = None      # Visibility of satellite (daylight, eclipsed)

        self.safe_mode_time = 0
        self.destroyed = False

        self.reserve_available = True

    def display_status(self):
        """Print simulated health metrics for the terminal interface."""
        print(f"Satellite: {self.name}")
        print(f"Battery: {self.battery:.1f}%")
        print(f"Temperature: {self.temperature:.1f} C")
        print(f"Sunlight: {self.sunlight}")
        print(f"Operating mode: {self.mode}")
        print(f"Elapsed time: {self.elapsed_time} minutes")

    def update_battery(self):
        """Apply randomized charging or discharge for one ten-minute step and clamp capacity."""
        if self.sunlight:
            self.battery += random.uniform(7.0, 12.0)

        elif self.mode == "SAFE MODE":
            self.battery -= random.uniform(1.0, 3.0)

        else:
            self.battery -= random.uniform(3.0, 6.0)

        # Additional battery penalty during extreme temperatures
        if self.temperature <= 0 or self.temperature >= 45:
            self.battery -= random.uniform(1.0, 2.0)

        if self.battery > 100:
            self.battery = 100.0

        if self.battery < 0:
            self.battery = 0.0

    def update_temperature(self):
        """Simulate heating in sunlight or cooling in eclipse for one step."""
        if self.sunlight:
            self.temperature += random.uniform(1.0, 3.0)
        else:
            self.temperature -= random.uniform(3.0, 5.0)

    def check_health(self):
        """Select NORMAL or SAFE MODE from active faults; destruction is irreversible."""
        if self.destroyed:
           return
        if len(self.get_faults()) > 0:
            self.mode = "SAFE MODE"
        else:
            self.mode = "NORMAL"

    def advance_time(self):
        """Update subsystems, evaluate faults and advance the mission clock by ten minutes."""
        if self.destroyed:
            return
        
        previous_mode = self.mode

        self.update_battery()
        self.update_temperature()
        self.check_health()
        self.elapsed_time += 10
        self.check_critical_failure(previous_mode)


    def update_orbital_data(self, data):
        """Copy orbital readings from a successful API response; preserve old data on failure."""
        if data is not None:
            self.latitude = data["latitude"]
            self.longitude = data["longitude"]
            self.altitude = data["altitude"]
            self.velocity = data["velocity"]
            self.visibility = data["visibility"]

    def display_orbital_data(self):
        """Print the latest available ISS readings in the terminal."""
        if self.latitude is None:
            print("Orbital data unavailable.")
            return

        print("--- ISS ORBITAL DATA ---")
        print(f"Latitude: {self.latitude:.2f} degrees")
        print(f"Longitude: {self.longitude:.2f} degrees")
        print(f"Altitude: {self.altitude:.2f} km")
        print(f"Velocity: {self.velocity:.2f} km/h")
        print(f"Visibility: {self.visibility}")

    def check_critical_failure(self, previous_mode):
        """Count consecutive safe-mode intervals and terminate the mission at the limit."""
        if self.mode == "SAFE MODE":
            if previous_mode == "SAFE MODE":
                self.safe_mode_time += 10
            else:
                self.safe_mode_time = 0
        else:
            self.safe_mode_time = 0

        if self.safe_mode_time >= self.FAILURE_TIME:
            self.destroyed = True
            self.mode = "DESTROYED"

    def get_faults(self):
        """Return all active battery and temperature faults using inclusive thresholds."""
        faults = []

        if self.battery <= self.LOW_BATTERY:
            faults.append("LOW BATTERY")

        if self.temperature >= self.HIGH_TEMP:
            faults.append("HIGH TEMPERATURE")

        if self.temperature <= self.LOW_TEMP:
            faults.append("LOW TEMPERATURE")

        return faults

    def emergency_cooling(self):
        """Spend ten battery percentage points to reduce excessive temperature by ten degrees."""
        if not self.destroyed and self.temperature >= self.HIGH_TEMP:
            if self.battery >= 10:
                self.temperature -= 10
                self.battery -= 10

        self.check_recovery()


    def emergency_heating(self):
        """Spend ten battery percentage points to raise low temperature by ten degrees."""
        if not self.destroyed and self.temperature <= self.LOW_TEMP:
            if self.battery >= 10:
                self.temperature += 10
                self.battery -= 10

        self.check_recovery()


    def emergency_power(self):
        """Use the one-time reserve to add up to twenty battery percentage points."""
        if not self.destroyed and self.reserve_available:
            if self.battery <= self.LOW_BATTERY:
                self.battery = min(100, self.battery + 20)
                self.reserve_available = False

        self.check_recovery()

    def check_recovery(self):
        """Reevaluate health after an intervention and clear the timer if all faults resolve."""
        if not self.destroyed:
            self.check_health()

            if self.mode == "NORMAL":
                self.safe_mode_time = 0
