import requests

URL = "https://api.wheretheiss.at/v1/satellites/25544"

def get_iss_data():
    try:
        response = requests.get(URL, timeout=10)
        response.raise_for_status()

        data = response.json()
        return data

    except requests.exceptions.RequestException as error:
        print(f"API connection error: {error}")
        return None