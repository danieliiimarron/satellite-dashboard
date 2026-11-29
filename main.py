from satellite import Satellite

def main():
    satellite1 = Satellite("SAT-01")
    satellite1.battery = 36.0
    satellite1.sunlight = False

    satellite1.display_status()

    for i in range(6):
        if i < 3:
            satellite1.sunlight = False
        else:
            satellite1.sunlight = True
        satellite1.advance_time()
        print()
        satellite1.display_status()

if __name__ == "__main__":
    main()