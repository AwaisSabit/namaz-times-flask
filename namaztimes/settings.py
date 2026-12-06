"""User settings and location, from the cookie and the session.

The chosen city (or custom coordinates) lives in the Flask session, so it
follows the visitor from page to page. The calculation settings — method,
Asr school, per-prayer minute adjustments, high-latitude method — live in
a cookie, so they survive between visits. Nothing is stored on the server.
"""

import json

from .cities import DEFAULT_CITY, get_city
from .methods import DEFAULT_ASR_SCHOOL, DEFAULT_METHOD
from .praytimes import PRAYERS

SETTINGS_COOKIE = "namaztimes_settings"

DEFAULT_SETTINGS = {
    "method": DEFAULT_METHOD,
    "asr_school": DEFAULT_ASR_SCHOOL,
    "high_latitude": "angle_based",
    "tune": {},
}


def get_settings(request):
    """Settings from the cookie, with defaults for anything missing."""
    settings = dict(DEFAULT_SETTINGS)
    settings["tune"] = {}
    raw = request.cookies.get(SETTINGS_COOKIE)
    if raw:
        try:
            saved = json.loads(raw)
        except (ValueError, TypeError):
            saved = {}
        if isinstance(saved, dict):
            for key in ("method", "asr_school", "high_latitude"):
                if isinstance(saved.get(key), str) and saved[key]:
                    settings[key] = saved[key]
            tune = saved.get("tune")
            if isinstance(tune, dict):
                for name in PRAYERS:
                    try:
                        value = int(tune.get(name) or 0)
                    except (TypeError, ValueError):
                        value = 0
                    if value:
                        settings["tune"][name] = value
    return settings


def settings_cookie_value(settings):
    """Serialise settings for the cookie."""
    return json.dumps(
        {
            "method": settings.get("method", DEFAULT_METHOD),
            "asr_school": settings.get("asr_school", DEFAULT_ASR_SCHOOL),
            "high_latitude": settings.get("high_latitude", "angle_based"),
            "tune": settings.get("tune") or {},
        }
    )


def get_location(session, args=None):
    """The visitor's location: city name, latitude, longitude, timezone.

    A ``?city=`` query overrides the session for one request. A custom
    location saved in the session (latitude, longitude, timezone) is used
    when no city is set.
    """
    args = args or {}
    city_name = args.get("city")
    if city_name:
        city = get_city(city_name)
        if city:
            return city
    saved = session.get("location")
    if isinstance(saved, dict) and "latitude" in saved:
        return {
            "name": saved.get("name", "Custom location"),
            "latitude": float(saved["latitude"]),
            "longitude": float(saved["longitude"]),
            "timezone": float(saved.get("timezone", 5.0)),
        }
    return dict(get_city(DEFAULT_CITY), name=DEFAULT_CITY)


def current_and_next(times, now_hours):
    """Find the current and next prayer for a time of day.

    ``times`` is a dict of prayer name to float hours (the five prayers;
    sunrise is not a prayer and is ignored). ``now_hours`` is the current
    time as float hours. Returns ``(current, next)`` where each is a
    prayer name or None. Before Fajr the current prayer is None and the
    next is Fajr; after Isha the current is Isha and the next is None
    (tomorrow's Fajr follows).
    """
    prayer_order = ["fajr", "dhuhr", "asr", "maghrib", "isha"]
    current = None
    next_prayer = None
    for name in prayer_order:
        value = times.get(name)
        if value is None:
            continue
        if value <= now_hours:
            current = name
        elif next_prayer is None:
            next_prayer = name
    return current, next_prayer
