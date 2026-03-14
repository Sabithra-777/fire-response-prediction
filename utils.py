# utils.py
import requests
import math

ORS_API_KEY = "YOUR_ORS_API_KEY_HERE"  # Replace with your key

# ── Geocode address → lat/lon using Nominatim (free, no key needed) ───────────
def geocode_address(address):
    url = "https://nominatim.openstreetmap.org/search"
    params = {"q": address, "format": "json", "limit": 1}
    headers = {"User-Agent": "FireDispatchPro/1.0"}
    try:
        r = requests.get(url, params=params, headers=headers, timeout=8)
        data = r.json()
        if data:
            return {
                "lat":   float(data[0]["lat"]),
                "lon":   float(data[0]["lon"]),
                "label": data[0]["display_name"],
            }
    except Exception as e:
        print(f"Geocode error: {e}")
    return None


# ── Find fire stations using Overpass API (OpenStreetMap) ─────────────────────
def find_fire_stations(lat, lon, radius_m=20000):
    url = "https://overpass-api.de/api/interpreter"
    query = f"""
    [out:json][timeout:10];
    (
      node["amenity"="fire_station"](around:{radius_m},{lat},{lon});
      way["amenity"="fire_station"](around:{radius_m},{lat},{lon});
    );
    out center 10;
    """
    try:
        r = requests.post(url, data={"data": query}, timeout=12)
        elements = r.json().get("elements", [])
        stations = []
        for el in elements:
            if el["type"] == "node":
                slat, slon = el["lat"], el["lon"]
            else:
                slat = el["center"]["lat"]
                slon = el["center"]["lon"]
            tags = el.get("tags", {})
            name = tags.get("name") or tags.get("operator") or "Fire Station"
            stations.append({
                "name":    name,
                "lat":     slat,
                "lon":     slon,
                "address": tags.get("addr:street", ""),
                "phone":   tags.get("phone", "—"),
            })
        return stations
    except Exception as e:
        print(f"Overpass error: {e}")
        return []


# ── Haversine distance ────────────────────────────────────────────────────────
def haversine(lat1, lon1, lat2, lon2):
    R = 6371
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = (math.sin(dlat/2)**2
         + math.cos(math.radians(lat1))
         * math.cos(math.radians(lat2))
         * math.sin(dlon/2)**2)
    return round(R * 2 * math.atan2(math.sqrt(a), math.sqrt(1-a)), 2)


# ── Get real road route from ORS ──────────────────────────────────────────────
def get_route(from_lon, from_lat, to_lon, to_lat):
    url = "https://api.openrouteservice.org/v2/directions/driving-car"
    headers = {
        "Authorization": ORS_API_KEY,
        "Content-Type":  "application/json",
    }
    body = {
        "coordinates": [[from_lon, from_lat], [to_lon, to_lat]],
        "instructions": False,
    }
    try:
        r = requests.post(url, json=body, headers=headers, timeout=8)
        route = r.json()["routes"][0]
        return {
            "distance_km":  round(route["summary"]["distance"] / 1000, 2),
            "duration_min": round(route["summary"]["duration"] / 60, 1),
            "geometry":     route["geometry"],
        }
    except Exception:
        # Fallback: straight-line estimate
        dist = haversine(from_lat, from_lon, to_lat, to_lon)
        return {
            "distance_km":  dist,
            "duration_min": round(dist * 2.8, 1),
            "geometry":     None,
        }


# ── Decode ORS polyline ───────────────────────────────────────────────────────
def decode_polyline(encoded):
    coords, index, lat, lng = [], 0, 0, 0
    while index < len(encoded):
        for is_lng in [False, True]:
            shift, result = 0, 0
            while True:
                b = ord(encoded[index]) - 63
                index += 1
                result |= (b & 0x1F) << shift
                shift += 5
                if b < 0x20:
                    break
            delta = ~(result >> 1) if result & 1 else result >> 1
            if is_lng:
                lng += delta
            else:
                lat += delta
        coords.append([lat / 1e5, lng / 1e5])
    return coords


# ── Rank all stations by real ETA ─────────────────────────────────────────────
def rank_stations(stations, inc_lat, inc_lon):
    ranked = []
    for s in stations:
        route = get_route(s["lon"], s["lat"], inc_lon, inc_lat)
        ranked.append({**s, **route})
    ranked.sort(key=lambda x: x["duration_min"])
    return ranked
