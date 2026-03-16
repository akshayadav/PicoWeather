"""
Load and save city configuration to local JSON file on Pico flash.
Falls back to config.py defaults if no file exists.
"""

import json
from config import CITIES as DEFAULT_CITIES

CITIES_FILE = "cities.json"


def load_cities():
    """
    Load city list from cities.json.
    Returns list of tuples: (name, display_name, lat, lon, utc_h, utc_m, uses_dst)
    Falls back to DEFAULT_CITIES if file missing or invalid.
    """
    try:
        with open(CITIES_FILE, "r") as f:
            city_list = json.load(f)

        if not city_list:
            return list(DEFAULT_CITIES)

        cities = []
        for c in city_list:
            cities.append((
                c["name"],
                c["display_name"],
                c["latitude"],
                c["longitude"],
                c["utc_offset_hours"],
                c["utc_offset_minutes"],
                c["uses_dst"],
            ))

        print("Loaded {} cities from flash".format(len(cities)))
        return cities

    except (OSError, ValueError, KeyError) as e:
        print("No saved cities, using defaults: {}".format(e))
        return list(DEFAULT_CITIES)


def save_cities(city_list):
    """
    Save city list (list of dicts) to cities.json.
    Returns True on success.
    """
    try:
        with open(CITIES_FILE, "w") as f:
            json.dump(city_list, f)
        print("Saved {} cities to flash".format(len(city_list)))
        return True
    except Exception as e:
        print("Error saving cities: {}".format(e))
        return False


def cities_to_json(cities_tuples):
    """Convert tuple-format cities to list of dicts for JSON/API responses."""
    result = []
    for c in cities_tuples:
        result.append({
            "name": c[0],
            "display_name": c[1],
            "latitude": c[2],
            "longitude": c[3],
            "utc_offset_hours": c[4],
            "utc_offset_minutes": c[5],
            "uses_dst": c[6],
        })
    return result
