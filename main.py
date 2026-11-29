from satellite import Satellite
from api import get_iss_data

def main():
    satellite1 = Satellite("SAT-01")

    data = get_iss_data()

    satellite1.update_orbital_data(data)

    print("--- MISSION CONTROL ---")
    satellite1.display_status()

    print()
    satellite1.display_orbital_data()

if __name__ == "__main__":
    main()