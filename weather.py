"""
Weather data fetcher using Open-Meteo API.
Free, no API key required.
"""

import urequests
import time


# WMO Weather interpretation codes -> (short description, icon key)
WMO_CODES = {
    0:  ("Clear",        "clear"),
    1:  ("Mostly Clear", "clear"),
    2:  ("Partly Cloudy","cloudy"),
    3:  ("Overcast",     "overcast"),
    45: ("Fog",          "fog"),
    48: ("Icy Fog",      "fog"),
    51: ("Light Drizzle","drizzle"),
    53: ("Drizzle",      "drizzle"),
    55: ("Heavy Drizzle","drizzle"),
    56: ("Frzn Drizzle", "drizzle"),
    57: ("Frzn Drizzle", "drizzle"),
    61: ("Light Rain",   "rain"),
    63: ("Rain",         "rain"),
    65: ("Heavy Rain",   "rain"),
    66: ("Frzn Rain",    "rain"),
    67: ("Frzn Rain",    "rain"),
    71: ("Light Snow",   "snow"),
    73: ("Snow",         "snow"),
    75: ("Heavy Snow",   "snow"),
    77: ("Snow Grains",  "snow"),
    80: ("Light Showers","rain"),
    81: ("Showers",      "rain"),
    82: ("Heavy Showers","rain"),
    85: ("Snow Showers", "snow"),
    86: ("Snow Showers", "snow"),
    95: ("Thunderstorm", "storm"),
    96: ("Hail Storm",   "storm"),
    99: ("Hail Storm",   "storm"),
}


# Cache: city_name -> {data, timestamp}
_cache = {}


def fetch_weather(city_name, lat, lon):
    """
    Fetch current weather for a city from Open-Meteo.
    Returns dict with keys: temp, wind, code, description, icon, or None on failure.
    Caches results.
    """
    url = (
        "https://api.open-meteo.com/v1/forecast?"
        "latitude={}&longitude={}"
        "&current_weather=true"
    ).format(lat, lon)

    try:
        response = urequests.get(url)
        data = response.json()
        response.close()

        cw = data["current_weather"]
        code = cw.get("weathercode", 0)
        desc, icon = WMO_CODES.get(code, ("Unknown", "clear"))

        result = {
            "temp": cw["temperature"],
            "wind": cw["windspeed"],
            "code": code,
            "description": desc,
            "icon": icon,
            "time": time.time(),
        }

        _cache[city_name] = result
        return result

    except Exception as e:
        print("Weather fetch error for {}: {}".format(city_name, e))
        return _cache.get(city_name)


def fetch_all(cities, wdt=None):
    """
    Fetch weather for all cities.
    cities: list of (name, display_name, lat, lon, ...) tuples.
    wdt: optional watchdog timer to feed between fetches.
    Returns dict: city_name -> weather_data.
    """
    results = {}
    for city in cities:
        name, _, lat, lon = city[0], city[1], city[2], city[3]
        data = fetch_weather(name, lat, lon)
        if data:
            results[name] = data
        if wdt:
            wdt.feed()
        time.sleep(0.5)  # small delay between requests to be polite
    return results


def get_cached(city_name):
    """Get cached weather data for a city, or None."""
    return _cache.get(city_name)


def cache_age(city_name):
    """Seconds since last fetch for a city, or -1 if no cache."""
    entry = _cache.get(city_name)
    if entry and "time" in entry:
        return time.time() - entry["time"]
    return -1
