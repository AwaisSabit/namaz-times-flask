"""Pakistani cities with real coordinates.

Every latitude and longitude here is the city centre as listed by standard
geographic sources (matching the coordinates other prayer-time sites use
for the same cities — for example Lahore 31.5204 N, 74.3587 E). All of
Pakistan uses one timezone, Asia/Karachi, UTC+5, with no daylight saving.
"""

CITIES = {
    "Lahore": {"latitude": 31.5204, "longitude": 74.3587, "timezone": 5.0},
    "Karachi": {"latitude": 24.8607, "longitude": 67.0011, "timezone": 5.0},
    "Islamabad": {"latitude": 33.6844, "longitude": 73.0479, "timezone": 5.0},
    "Rawalpindi": {"latitude": 33.6007, "longitude": 73.0679, "timezone": 5.0},
    "Faisalabad": {"latitude": 31.4504, "longitude": 73.1350, "timezone": 5.0},
    "Multan": {"latitude": 30.1575, "longitude": 71.5249, "timezone": 5.0},
    "Peshawar": {"latitude": 34.0151, "longitude": 71.5249, "timezone": 5.0},
    "Quetta": {"latitude": 30.1798, "longitude": 66.9750, "timezone": 5.0},
    "Sialkot": {"latitude": 32.4945, "longitude": 74.5229, "timezone": 5.0},
    "Gujranwala": {"latitude": 32.1877, "longitude": 74.1945, "timezone": 5.0},
    "Hyderabad": {"latitude": 25.3960, "longitude": 68.3578, "timezone": 5.0},
    "Bahawalpur": {"latitude": 29.3956, "longitude": 71.6722, "timezone": 5.0},
    "Sargodha": {"latitude": 32.0836, "longitude": 72.6711, "timezone": 5.0},
    "Abbottabad": {"latitude": 34.1688, "longitude": 73.2215, "timezone": 5.0},
    "Murree": {"latitude": 33.9060, "longitude": 73.3903, "timezone": 5.0},
    "Gilgit": {"latitude": 35.9208, "longitude": 74.3080, "timezone": 5.0},
    "Skardu": {"latitude": 35.2971, "longitude": 75.6333, "timezone": 5.0},
    "Muzaffarabad": {"latitude": 34.3700, "longitude": 73.4710, "timezone": 5.0},
}

DEFAULT_CITY = "Lahore"


def get_city(name):
    """Coordinates for a city name, or None when it is not listed.

    Matching is case-insensitive and ignores surrounding spaces.
    """
    if not name:
        return None
    wanted = name.strip().lower()
    for city_name, coords in CITIES.items():
        if city_name.lower() == wanted:
            return dict(coords, name=city_name)
    return None


def city_names():
    """City names in the order they are shown in the picker."""
    return list(CITIES)
