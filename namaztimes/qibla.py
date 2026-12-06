"""Qibla direction: great-circle bearing to the Kaaba.

The Qibla is the direction of the Kaaba in Makkah (21.4225 degrees North,
39.8262 degrees East). This module computes the initial great-circle
bearing from any latitude and longitude, measured clockwise from true
north, and the great-circle distance in kilometres.

The formula is the standard one:

    bearing = atan2(sin(dLon), cos(lat1) * tan(lat2) - sin(lat1) * cos(dLon))

For Lahore (31.5204 N, 74.3587 E) this gives about 260.3 degrees — just
south of due west — and a distance of about 3,598 km. For Makkah itself
the distance is zero and the bearing is undefined (the function returns
0 degrees in that case).
"""

import math

KAABA_LATITUDE = 21.4225
KAABA_LONGITUDE = 39.8262
EARTH_RADIUS_KM = 6371.0

COMPASS_POINTS = [
    "North",
    "North-Northeast",
    "Northeast",
    "East-Northeast",
    "East",
    "East-Southeast",
    "Southeast",
    "South-Southeast",
    "South",
    "South-Southwest",
    "Southwest",
    "West-Southwest",
    "West",
    "West-Northwest",
    "Northwest",
    "North-Northwest",
]


def compass_direction(bearing):
    """Nearest 16-point compass direction for a bearing in degrees."""
    index = int((bearing + 11.25) // 22.5) % 16
    return COMPASS_POINTS[index]


def qibla(latitude, longitude):
    """Return ``(bearing, distance_km)`` to the Kaaba.

    ``bearing`` is degrees clockwise from true north (0-360).
    ``distance_km`` is the great-circle distance in kilometres.
    """
    lat1 = math.radians(latitude)
    lon1 = math.radians(longitude)
    lat2 = math.radians(KAABA_LATITUDE)
    lon2 = math.radians(KAABA_LONGITUDE)
    dlon = lon2 - lon1

    y = math.sin(dlon)
    x = math.cos(lat1) * math.tan(lat2) - math.sin(lat1) * math.cos(dlon)
    bearing = (math.degrees(math.atan2(y, x)) + 360.0) % 360.0

    central_angle = math.acos(
        max(
            -1.0,
            min(
                1.0,
                math.sin(lat1) * math.sin(lat2)
                + math.cos(lat1) * math.cos(lat2) * math.cos(dlon),
            ),
        )
    )
    distance_km = central_angle * EARTH_RADIUS_KM
    if distance_km < 1.0:
        # Standing at the Kaaba: there is no direction to face.
        return 0.0, 0.0
    return bearing, distance_km


def qibla_description(latitude, longitude):
    """Human-readable Qibla description, e.g. ``260.3 degrees West``."""
    bearing, distance_km = qibla(latitude, longitude)
    direction = compass_direction(bearing)
    return {
        "bearing": round(bearing, 1),
        "direction": direction,
        "distance_km": round(distance_km),
        "text": f"{bearing:.1f}° {direction} — {distance_km:,.0f} km to Makkah",
    }
