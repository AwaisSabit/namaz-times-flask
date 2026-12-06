"""Named calculation methods and Asr schools.

A calculation method is a named set of rules: the sun's depression angle
for Fajr and Isha, the rule for Maghrib, and the Asr school. Each method
here is a real one used by a real organisation or community; the angles are
the published ones, not guesses.

The Dawat-e-Islami method lives in :mod:`namaztimes.dawateislami` and is
registered here so it appears alongside the rest.
"""

ASR_SCHOOLS = {
    "standard": {
        "label": "Standard (Shafi'i, Maliki, Hanbali)",
        "factor": 1,
        "description": "Asr begins when an object's shadow equals its own "
        "length, not counting the shadow at noon.",
    },
    "hanafi": {
        "label": "Hanafi",
        "factor": 2,
        "description": "Asr begins when an object's shadow is twice its "
        "own length, not counting the shadow at noon.",
    },
}

HIGH_LATITUDE_METHODS = {
    "angle_based": "Angle Based",
    "one_seventh": "One Seventh of the Night",
    "midnight": "Midnight (half the night)",
}

# Each method: Fajr angle, Isha angle (or Isha minutes after Maghrib),
# Maghrib rule. Maghrib is sunset unless "maghrib_minutes" is set.
METHODS = {
    "karachi": {
        "label": "Karachi — University of Islamic Sciences",
        "fajr_angle": 18.0,
        "isha_angle": 18.0,
        "isha_minutes": None,
        "maghrib_minutes": None,
        "description": "The standard method for Pakistan: Fajr and Isha "
        "at 18 degrees below the horizon.",
    },
    "muslim_world_league": {
        "label": "Muslim World League",
        "fajr_angle": 18.0,
        "isha_angle": 17.0,
        "isha_minutes": None,
        "maghrib_minutes": None,
        "description": "Fajr at 18 degrees, Isha at 17 degrees.",
    },
    "isna": {
        "label": "Islamic Society of North America",
        "fajr_angle": 15.0,
        "isha_angle": 15.0,
        "isha_minutes": None,
        "maghrib_minutes": None,
        "description": "Fajr and Isha at 15 degrees.",
    },
    "egypt": {
        "label": "Egyptian General Authority of Survey",
        "fajr_angle": 19.5,
        "isha_angle": 17.5,
        "isha_minutes": None,
        "maghrib_minutes": None,
        "description": "Fajr at 19.5 degrees, Isha at 17.5 degrees.",
    },
    "umm_al_qura": {
        "label": "Umm al-Qura University, Makkah",
        "fajr_angle": 18.5,
        "isha_angle": None,
        "isha_minutes": 90,
        "maghrib_minutes": None,
        "description": "Fajr at 18.5 degrees, Isha 90 minutes after Maghrib.",
    },
    "diyanet": {
        "label": "Diyanet (Turkey)",
        "fajr_angle": 18.0,
        "isha_angle": 17.0,
        "isha_minutes": None,
        "maghrib_minutes": None,
        "description": "Fajr at 18 degrees, Isha at 17 degrees.",
    },
    "kuwait": {
        "label": "Kuwait",
        "fajr_angle": 18.0,
        "isha_angle": 17.5,
        "isha_minutes": None,
        "maghrib_minutes": None,
        "description": "Fajr at 18 degrees, Isha at 17.5 degrees.",
    },
    "qatar": {
        "label": "Qatar",
        "fajr_angle": 18.0,
        "isha_angle": None,
        "isha_minutes": 90,
        "maghrib_minutes": None,
        "description": "Fajr at 18 degrees, Isha 90 minutes after Maghrib.",
    },
    "singapore": {
        "label": "Singapore",
        "fajr_angle": 20.0,
        "isha_angle": 18.0,
        "isha_minutes": None,
        "maghrib_minutes": None,
        "description": "Fajr at 20 degrees, Isha at 18 degrees.",
    },
    "france": {
        "label": "Union of Islamic Organisations of France",
        "fajr_angle": 12.0,
        "isha_angle": 12.0,
        "isha_minutes": None,
        "maghrib_minutes": None,
        "description": "Fajr and Isha at 12 degrees.",
    },
    "russia": {
        "label": "Russia (Spiritual Administration of Muslims)",
        "fajr_angle": 16.0,
        "isha_angle": 15.0,
        "isha_minutes": None,
        "maghrib_minutes": None,
        "description": "Fajr at 16 degrees, Isha at 15 degrees.",
    },
    "moonsighting": {
        "label": "Moonsighting Committee Worldwide",
        "fajr_angle": 18.0,
        "isha_angle": 18.0,
        "isha_minutes": None,
        "maghrib_minutes": None,
        "description": "Fajr and Isha at 18 degrees.",
    },
}

DEFAULT_METHOD = "karachi"
DEFAULT_ASR_SCHOOL = "hanafi"


def _dawat_e_islami_method():
    """The Dawat-e-Islami method, or None if its module is not present yet."""
    try:
        from .dawateislami import DAWAT_E_ISLAMI_METHOD

        return DAWAT_E_ISLAMI_METHOD
    except ImportError:
        return None


def _all_methods():
    methods = dict(METHODS)
    dawateislami = _dawat_e_islami_method()
    if dawateislami is not None:
        methods["dawat_e_islami"] = dawateislami
    return methods


def method_params(method_name, asr_school="hanafi", tune=None, high_latitude="angle_based"):
    """Build the parameter dict for :class:`PrayerCalculator`.

    Unknown method names fall back to the Karachi default. The Asr school
    sets the shadow factor; a per-prayer tune (minute offsets) and the
    high-latitude method can be layered on top.
    """
    all_methods = _all_methods()
    method = all_methods.get(method_name) or all_methods[DEFAULT_METHOD]
    school = ASR_SCHOOLS.get(asr_school) or ASR_SCHOOLS[DEFAULT_ASR_SCHOOL]
    params = {
        "fajr_angle": method["fajr_angle"],
        "isha_angle": method.get("isha_angle"),
        "isha_minutes": method.get("isha_minutes"),
        "maghrib_minutes": method.get("maghrib_minutes"),
        "dhuhr_minutes": 0,
        "asr_factor": school["factor"],
        "tune": dict(method.get("tune") or {}),
        "high_latitude": high_latitude,
    }
    if tune:
        for name, minutes in tune.items():
            params["tune"][name] = params["tune"].get(name, 0) + minutes
    return params


def method_choices():
    """Ordered ``(key, label)`` pairs for forms, Dawat-e-Islami first."""
    ordered = []
    dawateislami = _dawat_e_islami_method()
    if dawateislami is not None:
        ordered.append(("dawat_e_islami", dawateislami["label"]))
    ordered += [(key, METHODS[key]["label"]) for key in METHODS]
    return ordered


def describe_method(method_name):
    """Human-readable description of a method, for the settings page."""
    if method_name == "dawat_e_islami":
        dawateislami = _dawat_e_islami_method()
        if dawateislami is not None:
            return dawateislami["description"]
    method = METHODS.get(method_name) or METHODS[DEFAULT_METHOD]
    return method["description"]
