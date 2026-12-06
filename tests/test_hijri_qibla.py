"""Unit tests for the Hijri converter and the Qibla calculator.

The Hijri reference dates are real ones: 1 Ramadan 1447 AH fell on
18 February 2026 and 1 Ramadan 1448 AH falls on 8 February 2027 (the
tabular date; the announced date can differ by a day with moon sighting).
The Qibla bearings are the published great-circle values for the cities.
"""

from datetime import date

from namaztimes.hijri import (
    format_hijri,
    gregorian_to_hijri,
    gregorian_to_julian_day,
    hijri_to_julian_day,
)
from namaztimes.qibla import compass_direction, qibla, qibla_description


def test_hijri_6_december_2026():
    # 6 December 2026 is 25 Jumada al-Akhirah 1448 AH on the tabular
    # calendar (some locally announced dates say the 26th — the usual
    # one-day moon-sighting difference).
    assert gregorian_to_hijri(date(2026, 12, 6)) == (25, 6, 1448)


def test_hijri_first_of_ramadan_1448():
    # 1 Ramadan 1448 AH is 8 February 2027 on the tabular calendar.
    assert gregorian_to_hijri(date(2027, 2, 8)) == (1, 9, 1448)


def test_hijri_first_of_ramadan_1447():
    # 1 Ramadan 1447 AH was 18 February 2026.
    assert gregorian_to_hijri(date(2026, 2, 18)) == (1, 9, 1447)


def test_hijri_month_lengths_are_29_or_30_days():
    # Walk a whole Hijri year and check every month has 29 or 30 days.
    day, month, year = gregorian_to_hijri(date(2026, 6, 17))  # 1 Muharram 1448
    assert (day, month, year) == (1, 1, 1448)
    for expected_month in range(1, 13):
        jd = hijri_to_julian_day(1, expected_month, 1448)
        next_jd = hijri_to_julian_day(1, expected_month + 1, 1448) if expected_month < 12 else hijri_to_julian_day(1, 1, 1449)
        assert next_jd - jd in (29, 30)


def test_hijri_round_trip_through_julian_day():
    for gregorian in (
        date(2026, 12, 6),
        date(2027, 2, 8),
        date(2025, 3, 1),
        date(2030, 1, 1),
    ):
        hijri = gregorian_to_hijri(gregorian)
        jd_from_gregorian = gregorian_to_julian_day(
            gregorian.year, gregorian.month, gregorian.day
        )
        jd_from_hijri = hijri_to_julian_day(*hijri)
        assert jd_from_gregorian == jd_from_hijri


def test_hijri_year_moves_forward_with_gregorian_year():
    assert gregorian_to_hijri(date(2025, 6, 27))[2] == 1447
    assert gregorian_to_hijri(date(2026, 6, 26))[2] == 1448
    assert gregorian_to_hijri(date(2027, 6, 26))[2] == 1449


def test_format_hijri():
    assert format_hijri(date(2026, 12, 6)) == "25 Jumada al-Akhirah 1448 AH"
    assert format_hijri(date(2027, 2, 8)) == "1 Ramadan 1448 AH"
    assert format_hijri(date(2027, 2, 8), short=True) == "1 Ram 1448 AH"


def test_qibla_lahore():
    bearing, distance = qibla(31.5204, 74.3587)
    # Published value: about 260.3 degrees, about 3,598 km.
    assert bearing == qibla(31.5204, 74.3587)[0]
    assert abs(bearing - 260.3) < 0.5
    assert abs(distance - 3598) < 10


def test_qibla_other_pakistani_cities():
    # Published bearings: Karachi about 267.8, Islamabad about 255.9.
    assert abs(qibla(24.8607, 67.0011)[0] - 267.8) < 0.5
    assert abs(qibla(33.6844, 73.0479)[0] - 255.9) < 0.5


def test_qibla_bearing_always_between_0_and_360():
    for lat, lon in [(0, 0), (51.5, -0.12), (-33.9, 151.2), (35.7, 139.7)]:
        bearing, distance = qibla(lat, lon)
        assert 0.0 <= bearing < 360.0
        assert distance > 0


def test_qibla_at_makkah_is_zero():
    bearing, distance = qibla(21.4225, 39.8262)
    assert bearing == 0.0
    assert distance == 0.0


def test_qibla_description_lahore():
    result = qibla_description(31.5204, 74.3587)
    assert result["bearing"] == 260.4
    assert result["direction"] == "West"
    assert result["distance_km"] == 3598
    assert "260.4" in result["text"] and "3,598" in result["text"]


def test_compass_direction_points():
    assert compass_direction(0) == "North"
    assert compass_direction(90) == "East"
    assert compass_direction(180) == "South"
    assert compass_direction(270) == "West"
    assert compass_direction(260.4) == "West"
    assert compass_direction(255.9) == "West-Southwest"
    assert compass_direction(45) == "Northeast"
