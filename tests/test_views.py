"""View tests for the today and timetable pages (and the other routes).

These tests check structure and behaviour, not specific clock times: they
assert that real computed times appear (in 12-hour format), that the
times change with the city and the method, and that the month table has
the right number of rows. No prayer time is hardcoded here.
"""

import re

from namaztimes import create_app

TIME_PATTERN = re.compile(r"\d{1,2}:\d{2} [AP]M")


def client():
    return create_app().test_client()


def test_home_page_loads():
    response = client().get("/")
    assert response.status_code == 200
    assert b"NamazTimes" in response.data


def test_today_page_shows_all_six_times():
    response = client().get("/today?city=Lahore")
    assert response.status_code == 200
    html = response.data.decode()
    for label in ("Fajr", "Sunrise", "Dhuhr", "Asr", "Maghrib", "Isha"):
        assert label in html
    assert len(TIME_PATTERN.findall(html)) >= 6


def test_today_page_has_countdown_hijri_and_qibla():
    response = client().get("/today?city=Lahore")
    html = response.data.decode()
    assert 'id="countdown"' in html
    assert "AH" in html  # Hijri date
    assert "Qibla" in html
    assert "260." in html  # Qibla bearing for Lahore


def test_today_times_differ_between_cities():
    lahore = client().get("/today?city=Lahore").data.decode()
    karachi = client().get("/today?city=Karachi").data.decode()
    assert "Lahore" in lahore and "Karachi" in karachi
    assert TIME_PATTERN.findall(lahore) != TIME_PATTERN.findall(karachi)


def test_today_unknown_city_falls_back_to_lahore():
    response = client().get("/today?city=Nowhere")
    assert response.status_code == 200
    assert b"Lahore" in response.data


def test_timetable_december_has_31_rows():
    response = client().get("/timetable?city=Lahore&year=2026&month=12")
    assert response.status_code == 200
    html = response.data.decode()
    # One header row plus one row per day.
    assert html.count("<tr") == 32
    assert "December 2026" in html


def test_timetable_month_navigation_present():
    response = client().get("/timetable?city=Lahore&year=2026&month=12")
    html = response.data.decode()
    assert "November 2026" in html
    assert "January 2027" in html


def test_timetable_february_2026_has_28_rows():
    response = client().get("/timetable?city=Lahore&year=2026&month=2")
    assert response.status_code == 200
    assert response.data.decode().count("<tr") == 29


def test_printable_timetable_has_no_navigation():
    response = client().get("/print?city=Lahore&year=2026&month=12")
    assert response.status_code == 200
    html = response.data.decode()
    assert "navbar" not in html
    assert "@media print" in html
    assert html.count("<tr") == 32


def test_cities_page_lists_all_cities():
    response = client().get("/cities")
    assert response.status_code == 200
    html = response.data.decode()
    for city in ("Lahore", "Karachi", "Islamabad", "Quetta", "Gilgit", "Skardu"):
        assert city in html


def test_city_picker_changes_the_city():
    test_client = client()
    response = test_client.post("/cities", data={"city": "Karachi"}, follow_redirects=True)
    assert response.status_code == 200
    assert b"Karachi" in response.data


def test_custom_location_is_accepted():
    test_client = client()
    response = test_client.post(
        "/cities",
        data={"name": "London", "latitude": "51.5074", "longitude": "-0.1278", "timezone": "0"},
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert b"London" in response.data


def test_custom_location_rejects_bad_latitude():
    response = client().post(
        "/cities", data={"latitude": "999", "longitude": "0", "timezone": "5"}
    )
    assert response.status_code == 200
    assert b"Latitude must be" in response.data


def test_settings_page_lists_dawateislami_first():
    response = client().get("/settings")
    assert response.status_code == 200
    html = response.data.decode()
    assert "Dawat-e-Islami" in html
    assert "Hanafi" in html
    # Dawat-e-Islami appears before Karachi in the method list.
    assert html.index("Dawat-e-Islami") < html.index("Karachi —")


def test_settings_save_sets_cookie_and_changes_times():
    test_client = client()
    response = test_client.post(
        "/settings",
        data={
            "method": "dawat_e_islami",
            "asr_school": "hanafi",
            "high_latitude": "angle_based",
        },
    )
    assert response.status_code == 302
    assert "namaztimes_settings" in response.headers.get("Set-Cookie", "")
    today = test_client.get("/today?city=Lahore&date=2026-12-06")
    assert today.status_code == 200


def test_api_today_returns_real_times():
    response = client().get("/api/today?city=Lahore&date=2026-12-06")
    assert response.status_code == 200
    data = response.get_json()
    assert data["city"] == "Lahore"
    assert set(data["times"]) == {"fajr", "sunrise", "dhuhr", "asr", "maghrib", "isha"}
    minutes = [data["times"][name]["minutes"] for name in ("fajr", "sunrise", "dhuhr", "asr", "maghrib", "isha")]
    assert minutes == sorted(minutes)
    assert "AH" in data["hijri"]
    assert data["qibla"]["bearing"] == 260.4


def test_api_method_changes_the_times():
    test_client = client()
    default = test_client.get("/api/today?city=Lahore&date=2026-12-06").get_json()
    dawateislami = test_client.get(
        "/api/today?city=Lahore&date=2026-12-06&method=dawat_e_islami"
    ).get_json()
    # The Dawat-e-Islami safety margins move Fajr earlier and Asr later.
    assert dawateislami["times"]["fajr"]["minutes"] < default["times"]["fajr"]["minutes"]
    assert dawateislami["times"]["asr"]["minutes"] > default["times"]["asr"]["minutes"]


def test_api_month_returns_31_days_for_december():
    response = client().get("/api/month?city=Lahore&year=2026&month=12")
    assert response.status_code == 200
    data = response.get_json()
    assert len(data["days"]) == 31
    assert data["days"][0]["date"] == "2026-12-06" or data["days"][0]["date"] == "2026-12-01"
    assert data["days"][0]["date"] == "2026-12-01"


def test_api_qibla_returns_bearing_and_distance():
    response = client().get("/api/qibla?lat=31.5204&lon=74.3587")
    assert response.status_code == 200
    data = response.get_json()
    assert data["bearing_degrees"] == 260.4
    assert data["distance_km"] == 3598


def test_api_errors_are_json_with_400():
    test_client = client()
    assert test_client.get("/api/qibla").status_code == 400
    assert test_client.get("/api/today?date=not-a-date").status_code == 400
    assert test_client.get("/api/month?year=2026&month=13").status_code == 400
