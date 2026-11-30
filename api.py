# ====================================================================
# HTTP DEPENDENCY AND ENDPOINT
# ====================================================================

import requests

URL = "https://api.wheretheiss.at/v1/satellites/25544"

def get_iss_data():
    """Fetch ISS data and validate its structure and required keys; return None on failure."""
    try:
        response = requests.get(URL, timeout=10)
        response.raise_for_status()

        data = response.json()

        if not isinstance(data, dict):
            print("API Error: Unexpected response format.")
            return None

        required_fields = [
            "latitude",
            "longitude",
            "altitude",
            "velocity",
            "visibility",
            "footprint",
            "id",
            "timestamp"
        ]

        for field in required_fields:
            if field not in data:
                print(f"API Error: Missing field {field}")
                return None

        return data

    except requests.exceptions.Timeout:
        print("API Error: Request timed out.")

    except requests.exceptions.ConnectionError:
        print("API Error: Unable to connect to server.")

    except requests.exceptions.HTTPError as error:
        print(f"API Error: HTTP error - {error}")

    except requests.exceptions.RequestException as error:
        print(f"API Error: {error}")

    except ValueError:
        print("API Error: Invalid JSON response.")

    return None
