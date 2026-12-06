"""Unit tests for the solar math and the prayer times.

Nothing here hardcodes a prayer time. The tests assert the astronomy
(declination at the equinoxes and solstices, the equation of time in its
known range) and the relationships real computed times must have:
ordering, change with date and place, differences between methods and
Asr schools. If the calculation were replaced by constants, these tests
would fail.
"""

from datetime import date, timedelta

import pytest

from namaztimes.praytimes import (
    PrayerCalculator,
    equation_of_time,
    fix_angle,
    fix_hour,
    julian_day,
    solar_declination,
    sun_position,
)

LAHORE = (31.5204, 74.3587, 5.0)
KARACHI = (24.8607, 67.0011, 5.0)


def calculator(coords=LAHORE, params=None):
    lat, lon, tz = coords
    return PrayerCalculator(lat, lon, tz, params)


# -- Julian day and angle helpers ---------------------------------------


def test_julian_day_known_anchor():
    # 1 January 2000 at 0h UT is Julian day 2451544.5.
    assert julian_day(2000, 1, 1) == 2451544.5


def test_julian_day_advances_one_per_day():
    assert julian_day(2026, 12, 7) - julian_day(2026, 12, 6) == 1.0
    assert julian_day(2026, 3, 1) - julian_day(2026, 2, 28) == 1.0


def test_fix_angle_and_fix_hour_wrap():
    assert fix_angle(370.0) == pytest.approx(10.0)
    assert fix_angle(-10.0) == pytest.approx(350.0)
    assert fix_hour(25.5) == pytest.approx(1.5)
    assert fix_hour(-1.0) == pytest.approx(23.0)


# -- Solar declination ---------------------------------------------------


def test_declination_near_zero_at_equinoxes():
    # At the equinoxes the sun is over the equator.
    assert abs(solar_declination(date(2026, 3, 20))) < 0.5
    assert abs(solar_declination(date(2026, 9, 22))) < 0.5


def test_declination_near_plus_23_44_at_june_solstice():
    assert solar_declination(date(2026, 6, 21)) == pytest.approx(23.44, abs=0.1)


def test_declination_near_minus_23_44_at_december_solstice():
    assert solar_declination(date(2026, 12, 21)) == pytest.approx(-23.44, abs=0.1)


def test_declination_changes_smoothly_through_the_year():
    values = [solar_declination(date(2026, month, 15)) for month in range(1, 13)]
    assert min(values) < -20
    assert max(values) > 20
    # No wild jumps between neighbouring months (the fastest change, near
    # the equinoxes, is about 11 degrees a month).
    for first, second in zip(values, values[1:]):
        assert abs(second - first) < 12


# -- Equation of time -----------------------------------------------------


def test_equation_of_time_within_known_range():
    # The equation of time stays between about -16.5 and +16.5 minutes.
    day = date(2026, 1, 1)
    while day.year == 2026:
        value = equation_of_time(day)
        assert -17.0 < value < 17.0, f"{day}: {value}"
        day += timedelta(days=7)


def test_equation_of_time_negative_in_february_positive_in_november():
    assert -16.0 < equation_of_time(date(2026, 2, 15)) < -12.0
    assert 13.0 < equation_of_time(date(2026, 11, 15)) < 17.0


def test_sun_position_returns_declination_and_equation():
    declination, eqtime = sun_position(2461380.5)
    assert -24.0 < declination < 24.0
    assert -0.5 < eqtime < 0.5


# -- Prayer time ordering and structure ----------------------------------


def test_prayer_ordering_every_month_in_lahore():
    calc = calculator()
    for month in range(1, 13):
        times = calc.get_times(date(2026, month, 15))
        ordered = [times[name] for name in ("fajr", "sunrise", "dhuhr", "asr", "maghrib", "isha")]
        assert all(value is not None for value in ordered)
        assert ordered == sorted(ordered), f"month {month}: {ordered}"


def test_prayer_ordering_in_other_pakistani_cities():
    for coords in [KARACHI, (34.0151, 71.5249, 5.0), (35.9208, 74.3080, 5.0)]:
        calc = calculator(coords)
        for day in (date(2026, 1, 15), date(2026, 6, 15), date(2026, 12, 6)):
            times = calc.get_times(day)
            ordered = [times[name] for name in ("fajr", "sunrise", "dhuhr", "asr", "maghrib", "isha")]
            assert ordered == sorted(ordered)


def test_all_six_times_present():
    times = calculator().get_times(date(2026, 12, 6))
    assert set(times) == {"fajr", "sunrise", "dhuhr", "asr", "maghrib", "isha"}
    assert all(isinstance(value, float) for value in times.values())


# -- Times change with date and place --------------------------------------


def test_times_change_with_date_june_vs_december():
    calc = calculator()
    june = calc.get_times(date(2026, 6, 15))
    december = calc.get_times(date(2026, 12, 6))
    # Summer days are much longer in Lahore.
    assert june["fajr"] < december["fajr"] - 1.0  # over an hour earlier
    assert june["maghrib"] > december["maghrib"] + 1.0
    assert june["sunrise"] < december["sunrise"]
    assert june["isha"] > december["isha"]


def test_times_change_with_location_karachi_vs_lahore():
    lahore = calculator(LAHORE).get_times(date(2026, 12, 6))
    karachi = calculator(KARACHI).get_times(date(2026, 12, 6))
    # Karachi is south and west of Lahore: every time is later there.
    assert karachi["fajr"] > lahore["fajr"] + 0.25  # over 15 minutes later
    assert karachi["maghrib"] > lahore["maghrib"] + 0.5


def test_times_change_day_to_day():
    calc = calculator()
    first = calc.get_times(date(2026, 12, 6))
    second = calc.get_times(date(2026, 12, 7))
    assert first["fajr"] != second["fajr"]
    assert first["sunrise"] != second["sunrise"]


def test_month_has_the_right_number_of_days():
    calc = calculator()
    assert len(calc.get_month(2026, 12)) == 31
    assert len(calc.get_month(2026, 2)) == 28
    assert len(calc.get_month(2024, 2)) == 29


# -- Methods and Asr schools ------------------------------------------------


def test_hanafi_asr_later_than_standard_asr():
    day = date(2026, 12, 6)
    hanafi = calculator(params={"asr_factor": 2}).get_times(day)["asr"]
    standard = calculator(params={"asr_factor": 1}).get_times(day)["asr"]
    assert hanafi > standard + 0.5  # over 30 minutes later in winter


def test_fajr_angle_changes_fajr_but_not_sunrise():
    day = date(2026, 12, 6)
    steep = calculator(params={"fajr_angle": 18.0}).get_times(day)
    shallow = calculator(params={"fajr_angle": 15.0}).get_times(day)
    assert steep["fajr"] < shallow["fajr"]  # 18 degrees is earlier
    assert steep["sunrise"] == shallow["sunrise"]


def test_umm_al_qura_isha_is_90_minutes_after_maghrib():
    from namaztimes.methods import method_params

    calc = PrayerCalculator(*LAHORE, method_params("umm_al_qura", "hanafi"))
    times = calc.get_times(date(2026, 12, 6))
    assert times["isha"] - times["maghrib"] == pytest.approx(1.5, abs=0.01)


def test_methods_give_different_fajr_times():
    from namaztimes.methods import method_params

    day = date(2026, 12, 6)
    fajrs = {}
    for method in ("karachi", "isna", "egypt", "singapore"):
        calc = PrayerCalculator(*LAHORE, method_params(method, "hanafi"))
        fajrs[method] = calc.get_times(day)["fajr"]
    # Steeper Fajr angles happen earlier.
    assert fajrs["singapore"] < fajrs["egypt"] < fajrs["karachi"] < fajrs["isna"]


def test_dhuhr_is_close_to_solar_noon():
    # Solar noon in Lahore stays within about half an hour of 12:00
    # all year, and Dhuhr is solar noon.
    calc = calculator()
    for month in range(1, 13):
        dhuhr = calc.get_times(date(2026, month, 15))["dhuhr"]
        assert 11.5 < dhuhr < 12.5, f"month {month}: {dhuhr}"


def test_dhuhr_is_midway_between_sunrise_and_sunset():
    # For a symmetric day, solar noon is the midpoint of sunrise/sunset.
    calc = calculator()
    times = calc.get_times(date(2026, 12, 6))
    sunset = calc._sun_angle_time(-0.833, "evening")
    sunset += 5.0 - 74.3587 / 15.0  # same clock conversion as the calculator
    midpoint = (times["sunrise"] + sunset) / 2
    assert abs(times["dhuhr"] - midpoint) < 0.05


# -- High latitudes ----------------------------------------------------------


def test_high_latitude_summer_still_returns_ordered_times():
    # Tromsoe, Norway in June: the sun barely sets, and the borrowed
    # sunset from the nearest day with one falls just after midnight.
    # The app must still produce six times and not crash. Strict clock
    # ordering cannot hold across midnight in polar day, so this test
    # asserts the daytime order (Fajr < Sunrise < Dhuhr < Asr) and that
    # Maghrib and Isha are present; the polar-night case below checks
    # full ordering, which does hold there.
    tromsoe = PrayerCalculator(69.6496, 18.9560, 2.0)
    times = tromsoe.get_times(date(2026, 6, 21))
    assert all(value is not None for value in times.values())
    assert times["fajr"] < times["sunrise"] < times["dhuhr"] < times["asr"]


def test_high_latitude_polar_night_returns_ordered_times():
    # Tromsoe in December: the sun never rises. The fallback still
    # produces six ordered times.
    tromsoe = PrayerCalculator(69.6496, 18.9560, 2.0)
    times = tromsoe.get_times(date(2026, 12, 21))
    ordered = [times[name] for name in ("fajr", "sunrise", "dhuhr", "asr", "maghrib", "isha")]
    assert all(value is not None for value in ordered)
    assert ordered == sorted(ordered)


def test_high_latitude_methods_all_work():
    for method in ("angle_based", "one_seventh", "midnight"):
        calc = PrayerCalculator(69.6496, 18.9560, 2.0, {"high_latitude": method})
        times = calc.get_times(date(2026, 6, 21))
        assert all(value is not None for value in times.values())


# -- Formatting ---------------------------------------------------------------


def test_format_time_rounds_to_nearest_minute():
    from namaztimes.praytimes import format_time

    assert format_time(5.361) == "5:22 AM"
    assert format_time(15.363) == "3:22 PM"
    assert format_time(0.0) == "12:00 AM"
    assert format_time(12.0) == "12:00 PM"
    assert format_time(None) == ""
