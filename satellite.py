class Satellite:
    def __init__(self, name):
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

    def display_status(self):
        print(f"Satellite: {self.name}")
        print(f"Battery: {self.battery:.1f}%")
        print(f"Temperature: {self.temperature:.1f} C")
        print(f"Sunlight: {self.sunlight}")
        print(f"Operating mode: {self.mode}")
        print(f"Elapsed time: {self.elapsed_time} minutes")

    def update_battery(self):
        if self.sunlight:
            self.battery += 5.0
        elif self.mode == "SAFE MODE":
            self.battery -= 2.0
        else:
            self.battery -= 8.0

        if self.battery > 100:
            self.battery = 100.0

        if self.battery < 0:
            self.battery = 0.0

    def update_temperature(self):
        if self.sunlight:
            self.temperature += 2.0
        else:
            self.temperature -= 3.0

    def check_health(self):
        if self.battery <= 20:
            self.mode = "SAFE MODE"
        elif self.temperature >= 60:
            self.mode = "SAFE MODE"
        elif self.temperature <= -20:
            self.mode = "SAFE MODE"
        else:
            self.mode = "NORMAL"

    def advance_time(self):
        if self.destroyed:
            return
        self.update_battery()
        self.update_temperature()
        self.check_health()
        self.elapsed_time += 10
        self.check_critical_failure()


    def update_orbital_data(self, data):
        if data is not None:
            self.latitude = data["latitude"]
            self.longitude = data["longitude"]
            self.altitude = data["altitude"]
            self.velocity = data["velocity"]
            self.visibility = data["visibility"]

    def display_orbital_data(self):
        if self.latitude is None:
            print("Orbital data unavailable.")
            return

        print("--- ISS ORBITAL DATA ---")
        print(f"Latitude: {self.latitude:.2f} degrees")
        print(f"Longitude: {self.longitude:.2f} degrees")
        print(f"Altitude: {self.altitude:.2f} km")
        print(f"Velocity: {self.velocity:.2f} km/h")
        print(f"Visibility: {self.visibility}")

    def check_critical_failure(self):
        if self.mode == "SAFE MODE":
            self.safe_mode_time += 10
        else:
            self.safe_mode_time = 0

        if self.safe_mode_time >= 30:
            self.destroyed = True
            self.mode = "DESTROYED"