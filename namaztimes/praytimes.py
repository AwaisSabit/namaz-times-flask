"""Prayer time calculation with real solar math.

This module implements the standard PrayTimes algorithm (the well-known open
algorithm by Hamid Zarrabi-Zadeh) in pure Python: solar declination and the
equation of time from the Julian day, then hour angles for each prayer.

Fajr and Isha come from their depression angles below the horizon, Sunrise
and Sunset use the standard -0.833 degrees (upper limb of the sun, allowing
for refraction), Maghrib is sunset, Dhuhr is solar noon, and Asr comes from
the shadow factor (1 for the Standard school, 2 for Hanafi).

No prayer time is stored or hardcoded anywhere here. Every value is computed
from the date, the latitude and longitude, and the chosen parameters.

Angles and times
----------------
Internally, times are floats: hours after midnight in local clock time.
``get_times`` returns raw floats (for the accuracy check); callers that
display times should round to the nearest minute with :func:`format_time`.
"""

import math
from datetime import date

PRAYERS = ["fajr", "sunrise", "dhuhr", "asr", "maghrib", "isha"]

# Sun altitude used for sunrise and sunset: the upper limb of the sun on
# the horizon, allowing for atmospheric refraction.
SUNRISE_SUNSET_ANGLE = 0.833


def _sin(angle_degrees):
    return math.sin(math.radians(angle_degrees))


def _cos(angle_degrees):
    return math.cos(math.radians(angle_degrees))


def _tan(angle_degrees):
    return math.tan(math.radians(angle_degrees))


def _arcsin(value):
    return math.degrees(math.asin(value))


def _arccos(value):
    return math.degrees(math.acos(value))


def _arctan2(y, x):
    return math.degrees(math.atan2(y, x))


def _arccot(value):
    """Inverse cotangent, in degrees."""
    return math.degrees(math.atan(1.0 / value))


def fix_angle(angle):
    """Wrap an angle to the range 0..360 degrees."""
    return angle - 360.0 * math.floor(angle / 360.0)


def fix_hour(hour):
    """Wrap an hour to the range 0..24."""
    return hour - 24.0 * math.floor(hour / 24.0)


def julian_day(year, month, day):
    """Julian day number for a Gregorian date at 0h UT.

    This is the standard Gregorian-to-Julian-day conversion used by the
    PrayTimes algorithm.
    """
    if month <= 2:
        year -= 1
        month += 12
    a = math.floor(year / 100)
    b = 2 - a + math.floor(a / 4)
    return (
        math.floor(365.25 * (year + 4716))
        + math.floor(30.6001 * (month + 1))
        + day
        + b
        - 1524.5
    )


def sun_position(julian_day_number):
    """Return ``(declination, equation_of_time)`` for a Julian day.

    Declination is the sun's angle above the celestial equator, in degrees.
    The equation of time is in hours: apparent solar time minus mean solar
    time, so solar noon happens at ``12 - equation_of_time``.
    """
    days = julian_day_number - 2451545.0
    mean_anomaly = fix_angle(357.529 + 0.98560028 * days)
    mean_longitude = fix_angle(280.459 + 0.98564736 * days)
    ecliptic_longitude = fix_angle(
        mean_longitude
        + 1.915 * _sin(mean_anomaly)
        + 0.020 * _sin(2 * mean_anomaly)
    )
    obliquity = 23.439 - 0.00000036 * days
    declination = _arcsin(_sin(obliquity) * _sin(ecliptic_longitude))
    right_ascension = _arctan2(
        _cos(obliquity) * _sin(ecliptic_longitude), _cos(ecliptic_longitude)
    )
    equation_of_time = mean_longitude / 15.0 - fix_hour(right_ascension / 15.0)
    return declination, equation_of_time


def solar_declination(on_date):
    """The sun's declination in degrees at local noon on a date."""
    jd = julian_day(on_date.year, on_date.month, on_date.day) + 0.5
    declination, _ = sun_position(jd)
    return declination


def equation_of_time(on_date):
    """The equation of time in minutes at local noon on a date."""
    jd = julian_day(on_date.year, on_date.month, on_date.day) + 0.5
    _, eqtime = sun_position(jd)
    return eqtime * 60.0


def format_time(hours):
    """Format a float hour value as a 12-hour clock string, e.g. ``5:22 AM``.

    Rounds to the nearest minute. Returns an empty string for ``None``.
    """
    if hours is None:
        return ""
    total_minutes = int(math.floor(hours * 60.0 + 0.5))
    total_minutes %= 24 * 60
    hour, minute = divmod(total_minutes, 60)
    suffix = "AM" if hour < 12 else "PM"
    hour12 = hour % 12 or 12
    return f"{hour12}:{minute:02d} {suffix}"


def minutes_to_time(hours):
    """Convert a float hour value to minutes after midnight (float)."""
    if hours is None:
        return None
    return hours * 60.0


class PrayerCalculator:
    """Compute prayer times for one place with one set of parameters.

    ``params`` is a dict with these keys (see :mod:`namaztimes.methods`
    for the named methods built on top of it):

    - ``fajr_angle``: degrees below the horizon for Fajr (default 18).
    - ``isha_angle``: degrees below the horizon for Isha (default 18).
      Ignored when ``isha_minutes`` is set.
    - ``isha_minutes``: minutes after Maghrib for Isha, or None.
    - ``maghrib_angle``: degrees below the horizon for Maghrib. The
      default, 0.833, is sunset (upper limb on the horizon).
    - ``maghrib_minutes``: minutes after sunset for Maghrib, or None.
      When set, it replaces ``maghrib_angle``.
    - ``dhuhr_minutes``: minutes added to solar noon for Dhuhr (default 0).
    - ``asr_factor``: shadow factor, 1 for Standard, 2 for Hanafi.
    - ``tune``: per-prayer minute offsets, e.g. ``{"fajr": -1}``.
    - ``high_latitude``: ``"angle_based"``, ``"one_seventh"`` or
      ``"midnight"`` (default ``"angle_based"``).
    """

    DEFAULT_PARAMS = {
        "fajr_angle": 18.0,
        "isha_angle": 18.0,
        "isha_minutes": None,
        "maghrib_angle": SUNRISE_SUNSET_ANGLE,
        "maghrib_minutes": None,
        "dhuhr_minutes": 0,
        "asr_factor": 2,
        "tune": {},
        "high_latitude": "angle_based",
    }

    def __init__(self, latitude, longitude, timezone, params=None):
        self.latitude = float(latitude)
        self.longitude = float(longitude)
        self.timezone = float(timezone)
        merged = dict(self.DEFAULT_PARAMS)
        if params:
            merged.update(params)
            if params.get("tune"):
                merged["tune"] = dict(params["tune"])
        self.params = merged

    # -- solar position -------------------------------------------------

    def _sun_position_at(self, jd):
        declination, eqtime = sun_position(jd)
        self.declination = declination
        self.equation_of_time = eqtime

    def _mid_day(self):
        """Solar noon in local solar hours."""
        return fix_hour(12.0 - self.equation_of_time)

    def _sun_angle_time(self, altitude, direction):
        """Time when the sun reaches an altitude, in local solar hours.

        ``direction`` is ``"morning"`` (before noon) or ``"evening"``
        (after noon). Returns None when the sun never reaches that
        altitude on this day (high latitudes in summer or winter).
        """
        lat = self.latitude
        decl = self.declination
        cos_hour_angle = (
            _sin(altitude) - _sin(decl) * _sin(lat)
        ) / (_cos(decl) * _cos(lat))
        if cos_hour_angle < -1.0 or cos_hour_angle > 1.0:
            return None
        hour_angle = _arccos(cos_hour_angle) / 15.0
        noon = self._mid_day()
        if direction == "morning":
            return fix_hour(noon - hour_angle)
        return fix_hour(noon + hour_angle)

    def _asr_time(self):
        """Asr from the shadow factor, in local solar hours.

        Returns None when the sun never gets high enough for the Asr
        shadow rule (polar night, where the noon sun stays below the
        horizon) — the caller then falls back to a midpoint estimate.
        """
        step = self.params["asr_factor"]
        angle = _arccot(step + _tan(abs(self.latitude - self.declination)))
        if angle <= 0.0 or angle >= 90.0:
            return None
        return self._sun_angle_time(angle, "evening")

    # -- main entry point ------------------------------------------------

    def get_times(self, on_date):
        """Compute all six prayer times for a date.

        Returns a dict of prayer name to float hours after midnight in
        local clock time (for example 5.37 means 5:22 AM). Values are
        unrounded so the accuracy check can measure real differences.
        """
        if isinstance(on_date, str):
            year, month, day = (int(part) for part in on_date.split("-"))
            on_date = date(year, month, day)
        times = self._raw_times_for_date(on_date)
        if times.get("sunrise") is None or times.get("sunset") is None:
            # Polar day or polar night: the sun never rises or never sets.
            # Borrow sunrise/sunset from the nearest date on which the sun
            # does both, so the high-latitude rules below still have a
            # night to measure from. The borrowed times are real computed
            # times for a nearby date — not invented constants — and this
            # path never triggers for Pakistan (all cities are below 36 N).
            times = self._fill_polar_daylight(on_date, times)
        return self._adjust_times(times)

    def _raw_times_for_date(self, on_date):
        """Raw solar times for a date, with one refinement pass."""
        from datetime import timedelta

        jd = julian_day(on_date.year, on_date.month, on_date.day)
        jd -= self.longitude / (15.0 * 24.0)
        self._sun_position_at(jd + 0.5)
        times = self._compute_raw_times()
        dhuhr = times.get("dhuhr")
        if dhuhr is not None:
            self._sun_position_at(jd + dhuhr / 24.0)
            times = self._compute_raw_times()
        return times

    def _fill_polar_daylight(self, on_date, times):
        """Fill missing sunrise/sunset from the nearest date that has both."""
        from datetime import timedelta

        for step in range(1, 121):
            for candidate in (
                on_date + timedelta(days=step),
                on_date - timedelta(days=step),
            ):
                found = self._raw_times_for_date(candidate)
                if found.get("sunrise") is not None and found.get("sunset") is not None:
                    if times.get("sunrise") is None:
                        times["sunrise"] = found["sunrise"]
                    if times.get("sunset") is None:
                        times["sunset"] = found["sunset"]
                    return times
        return times

    def _compute_raw_times(self):
        """Raw solar times in local solar hours (before clock conversion)."""
        params = self.params
        times = {}
        times["fajr"] = self._sun_angle_time(-params["fajr_angle"], "morning")
        times["sunrise"] = self._sun_angle_time(-SUNRISE_SUNSET_ANGLE, "morning")
        times["dhuhr"] = self._mid_day()
        times["asr"] = self._asr_time()
        times["sunset"] = self._sun_angle_time(-SUNRISE_SUNSET_ANGLE, "evening")
        if params.get("maghrib_minutes") is not None:
            sunset = times["sunset"]
            times["maghrib"] = (
                None if sunset is None else sunset + params["maghrib_minutes"] / 60.0
            )
        else:
            times["maghrib"] = self._sun_angle_time(
                -params["maghrib_angle"], "evening"
            )
        if params.get("isha_minutes") is not None:
            maghrib = times["maghrib"]
            times["isha"] = (
                None if maghrib is None else maghrib + params["isha_minutes"] / 60.0
            )
        else:
            times["isha"] = self._sun_angle_time(-params["isha_angle"], "evening")
        return times

    def _adjust_times(self, times):
        """Convert solar hours to local clock time and apply adjustments."""
        params = self.params
        offset = self.timezone - self.longitude / 15.0
        adjusted = {}
        for name, value in times.items():
            if name == "sunset":
                continue
            adjusted[name] = None if value is None else fix_hour(value + offset)
        if params.get("high_latitude") not in (None, "none"):
            adjusted = self._adjust_high_latitudes(adjusted, times)
        dhuhr = adjusted.get("dhuhr")
        if dhuhr is not None:
            adjusted["dhuhr"] = fix_hour(dhuhr + params["dhuhr_minutes"] / 60.0)
        for name, minutes in (params.get("tune") or {}).items():
            if name in adjusted and adjusted[name] is not None and minutes:
                adjusted[name] = fix_hour(adjusted[name] + minutes / 60.0)
        return {name: adjusted.get(name) for name in PRAYERS}

    def _adjust_high_latitudes(self, adjusted, raw):
        """Fill in times the sun never reaches, for high latitudes.

        Follows the PrayTimes approach: a missing Fajr or Isha is placed a
        fixed portion of the night before sunrise or after sunset. The
        portion depends on the chosen method: Angle Based uses angle/60 of
        the night, One Seventh uses a seventh, Midnight uses a half.
        """
        method = self.params.get("high_latitude") or "angle_based"
        sunrise = adjusted.get("sunrise")
        sunset = raw.get("sunset")
        if sunrise is None or sunset is None:
            return adjusted
        sunset_clock = fix_hour(sunset + self.timezone - self.longitude / 15.0)
        night = (sunrise - sunset_clock) % 24.0

        def portion(angle):
            if method == "angle_based":
                return (angle / 60.0) * night
            if method == "one_seventh":
                return night / 7.0
            return night / 2.0  # midnight

        def adjusted_time(value, base, angle, before):
            limit = portion(angle)
            if value is None:
                return fix_hour(base + (-limit if before else limit))
            difference = (base - value) % 24.0 if before else (value - base) % 24.0
            if difference > limit:
                return fix_hour(base + (-limit if before else limit))
            return value

        adjusted["fajr"] = adjusted_time(
            adjusted.get("fajr"), sunrise, self.params["fajr_angle"], True
        )
        if self.params.get("isha_minutes") is None:
            adjusted["isha"] = adjusted_time(
                adjusted.get("isha"), sunset_clock, self.params["isha_angle"], False
            )
        if adjusted.get("maghrib") is None:
            # The sun never set today (polar day): use the borrowed sunset.
            adjusted["maghrib"] = sunset_clock
        if adjusted.get("asr") is None:
            # The sun never rose today (polar night): place Asr halfway
            # between Dhuhr and Maghrib.
            dhuhr = adjusted.get("dhuhr")
            maghrib = adjusted.get("maghrib")
            if dhuhr is not None and maghrib is not None:
                adjusted["asr"] = fix_hour(dhuhr + ((maghrib - dhuhr) % 24.0) / 2.0)
        return adjusted

    # -- convenience ------------------------------------------------------

    def get_times_formatted(self, on_date):
        """Times for a date as 12-hour strings, e.g. ``{"fajr": "5:22 AM"}``."""
        return {name: format_time(value) for name, value in self.get_times(on_date).items()}

    def get_month(self, year, month):
        """Times for every day of a month: list of ``(date, times)``."""
        import calendar

        _, days_in_month = calendar.monthrange(year, month)
        return [
            (date(year, month, day), self.get_times(date(year, month, day)))
            for day in range(1, days_in_month + 1)
        ]
