"""Gregorian to Hijri date conversion (Kuwaiti tabular algorithm).

The Islamic calendar is lunar. This module converts a Gregorian date to a
Hijri date using the Kuwaiti algorithm — the standard tabular (calculated)
Islamic calendar, the same arithmetic used by most converters and by the
Umm al-Qura calendar's tabular form.

Important honesty note: this is the *calculated* date. The real start of a
Hijri month depends on the sighting of the new moon, which varies by place
and weather, so the date shown here can differ from the locally announced
date by a day. The app and the README both say so wherever the Hijri date
is shown.
"""

from datetime import date

HIJRI_MONTHS = [
    "Muharram",
    "Safar",
    "Rabi al-Awwal",
    "Rabi al-Thani",
    "Jumada al-Ula",
    "Jumada al-Akhirah",
    "Rajab",
    "Shaban",
    "Ramadan",
    "Shawwal",
    "Dhul-Qadah",
    "Dhul-Hijjah",
]

HIJRI_MONTHS_SHORT = [
    "Muh",
    "Saf",
    "Rabi I",
    "Rabi II",
    "Jum I",
    "Jum II",
    "Raj",
    "Sha",
    "Ram",
    "Shaw",
    "Dhu Q",
    "Dhu H",
]


def gregorian_to_julian_day(year, month, day):
    """Julian day number for a Gregorian date at noon."""
    if month <= 2:
        year -= 1
        month += 12
    a = year // 100
    b = 2 - a + a // 4
    return int(365.25 * (year + 4716)) + int(30.6001 * (month + 1)) + day + b - 1524


def julian_day_to_hijri(julian_day):
    """Convert a Julian day number to (Hijri day, month, year).

    The Kuwaiti algorithm, as published in "Calendrical Calculations".
    """
    days = julian_day - 1948440 + 10632
    cycles = (days - 1) // 10631
    days = days - 10631 * cycles + 354
    j = ((10985 - days) // 5316) * ((50 * days) // 17719) + (days // 5670) * (
        (43 * days) // 15238
    )
    days = (
        days
        - ((30 - j) // 15) * ((17719 * j) // 50)
        - (j // 16) * ((15238 * j) // 43)
        + 29
    )
    month = (24 * days) // 709
    day = days - (709 * month) // 24
    year = 30 * cycles + j - 30
    return day, month, year


def gregorian_to_hijri(on_date):
    """Convert a Gregorian date to ``(day, month, year)`` in Hijri."""
    if isinstance(on_date, str):
        year, month, day = (int(part) for part in on_date.split("-"))
        on_date = date(year, month, day)
    julian_day = gregorian_to_julian_day(on_date.year, on_date.month, on_date.day)
    return julian_day_to_hijri(julian_day)


def hijri_to_julian_day(day, month, year):
    """Julian day number for a Hijri date (inverse of the conversion)."""
    return (
        (11 * year + 3) // 30
        + 354 * year
        + 30 * month
        - (month - 1) // 2
        + day
        + 1948440
        - 385
    )


def format_hijri(on_date, short=False):
    """Format a Gregorian date as a Hijri date string.

    For example ``26 Jumada al-Akhirah 1448 AH``. Set ``short=True`` for
    the abbreviated month name.
    """
    day, month, year = gregorian_to_hijri(on_date)
    names = HIJRI_MONTHS_SHORT if short else HIJRI_MONTHS
    return f"{day} {names[month - 1]} {year} AH"
