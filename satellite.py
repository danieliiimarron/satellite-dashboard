class Satellite:
    def __init__(self, name):
        self.name = name            # Satellite identifier
        self.battery = 100.0        # Remaining battery percentage
        self.temperature = 25.0     # Internal temperature, in Celsius
        self.sunlight = True        # Whether sunlight is available or not
        self.mode = "NORMAL"        # Current operating mode
        self.elapsed_time = 0       # Simulated mission time in minutes

    def display_status(self):
        print(f"Satellite: {self.name}")
        print(f"Battery: {self.battery:.1f}%")
        print(f"Temperature: {self.temperature:.1f} C")
        print(f"Sunlight: {self.sunlight}")
        print(f"Operating mode: {self.mode}")
        print(f"Elapsed time: {self.elapsed_time} minutes")