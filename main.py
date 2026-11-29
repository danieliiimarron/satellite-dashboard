from satellite import Satellite

def main():
    satellite1 = Satellite("SAT-01")
    satellite1.battery = 75.0

    satellite1.display_status()

    satellite1.sunlight = False;

    for i in range(9):
        if i < 5:
            satellite1.sunlight = True
        else:
            satellite1.sunlight = False
        
        satellite1.advance_time()
        satellite1.display_status()
        print()

if __name__ == "__main__":
    main()