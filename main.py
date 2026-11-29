from satellite import Satellite

def main():
    satellite1 = Satellite("SAT-01")
    satellite1.battery = 100.0

    print("--- INITIAL STATUS ---")
    satellite1.display_status()

    satellite1.sunlight = False;

    for i in range(6):
        satellite1.advance_time()

        print(f"\n--- AFTER {satellite1.elapsed_time} MINUTES ---")
        satellite1.display_status()

if __name__ == "__main__":
    main()