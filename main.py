from satellite import Satellite

def main():
    satellite1 = Satellite("SAT-01")
    satellite2 = Satellite("SAT-02")

    satellite2.battery = 75.0

    print("--- MISSION CONTROL ---")
    satellite1.display_status()
    print()
    satellite2.display_status()

if __name__ == "__main__":
    main()