import requests
import pandas as pd
import time
from datetime import datetime

API_KEY = "YOUR_API_KEY_HERE"  # Replace with your Google Maps API key

FIRE_STATIONS = [
    {"name": "Anna Nagar Fire Station",  "coords": "13.0865,80.2100"},
    {"name": "T Nagar Fire Station",     "coords": "13.0418,80.2341"},
    {"name": "Guindy Fire Station",      "coords": "13.0067,80.2205"},
    {"name": "Adyar Fire Station",       "coords": "13.0012,80.2565"},
    {"name": "Tambaram Fire Station",    "coords": "12.9249,80.1000"},
]

INCIDENT_LOCATIONS = [
    "13.0827,80.2707",  # Egmore
    "13.0604,80.2496",  # Nungambakkam
    "13.0878,80.2785",  # Perambur
]


def get_travel_time(origin_coords, destination_coords):
    url = (
        f"https://maps.googleapis.com/maps/api/distancematrix/json"
        f"?origins={origin_coords}"
        f"&destinations={destination_coords}"
        f"&departure_time=now"
        f"&traffic_model=best_guess"
        f"&key={API_KEY}"
    )
    try:
        response = requests.get(url, timeout=10).json()
        element = response["rows"][0]["elements"][0]
        if element["status"] != "OK":
            return None
        return {
            "distance_km": round(element["distance"]["value"] / 1000, 2),
            "duration_min": round(element["duration"]["value"] / 60, 2),
            "traffic_duration_min": round(element["duration_in_traffic"]["value"] / 60, 2),
        }
    except Exception as e:
        print(f"  API Error: {e}")
        return None


def collect_data():
    records = []
    now = datetime.now()

    for incident in INCIDENT_LOCATIONS:
        print(f"\nIncident at: {incident}")
        for station in FIRE_STATIONS:
            print(f"  Querying {station['name']}...", end=" ")
            result = get_travel_time(station["coords"], incident)
            if result:
                records.append({
                    "timestamp": now.strftime("%Y-%m-%d %H:%M"),
                    "hour_of_day": now.hour,
                    "day_of_week": now.weekday(),
                    "station_name": station["name"],
                    "station_coords": station["coords"],
                    "incident_coords": incident,
                    **result,
                })
                print(f"✓ {result['traffic_duration_min']} min (traffic)")
            else:
                print("✗ Failed")
            time.sleep(0.5)

    if records:
        df = pd.DataFrame(records)
        df.to_csv("real_traffic_data.csv", index=False)
        print(f"\nSaved {len(df)} records to real_traffic_data.csv")
        print(df[["station_name", "distance_km", "duration_min", "traffic_duration_min"]].to_string(index=False))
    else:
        print("No data collected. Check your API key.")


if __name__ == "__main__":
    if API_KEY == "YOUR_API_KEY_HERE":
        print("⚠ Please set your Google Maps API key in this file first.")
    else:
        collect_data()
