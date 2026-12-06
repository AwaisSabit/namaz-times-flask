"""Smoke test for NamazTimes.

Checks every page and API endpoint returns the right status and real
computed data, using Flask's test client. Run it before any release:

    python scripts/smoke_test.py

Exits 0 when every check passes, 1 when any check fails. This is a
black-box check: it only reads responses, it does not change anything.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from namaztimes import create_app  # noqa: E402

checks = []


def check(name, condition, detail=""):
    checks.append((name, bool(condition), detail))
    mark = "PASS" if condition else "FAIL"
    print(f"[{mark}] {name}" + (f" — {detail}" if detail else ""))


def main():
    app = create_app()
    client = app.test_client()

    response = client.get("/")
    check("home page returns 200", response.status_code == 200)

    response = client.get("/today?city=Lahore")
    check("today page returns 200", response.status_code == 200)
    html = response.data.decode()
    check(
        "today page shows six prayer times",
        all(label in html for label in ("Fajr", "Sunrise", "Dhuhr", "Asr", "Maghrib", "Isha")),
    )
    check("today page shows the Hijri date", "AH" in html)
    check("today page shows the Qibla", "Qibla" in html)
    check("today page has the countdown", 'id="countdown"' in html)

    response = client.get("/timetable?city=Lahore&year=2026&month=12")
    check("timetable page returns 200", response.status_code == 200)
    check(
        "timetable has 31 day rows",
        response.data.decode().count("<tr") == 32,
        "32 table rows (header + 31 days)",
    )

    response = client.get("/print?city=Lahore&year=2026&month=12")
    check("print page returns 200", response.status_code == 200)
    check("print page has no navigation", "navbar" not in response.data.decode())

    response = client.get("/cities")
    check("cities page returns 200", response.status_code == 200)
    check(
        "cities page lists the Pakistani cities",
        all(city in response.data.decode() for city in ("Lahore", "Karachi", "Gilgit")),
    )

    response = client.get("/settings")
    check("settings page returns 200", response.status_code == 200)
    check("settings lists Dawat-e-Islami", "Dawat-e-Islami" in response.data.decode())

    response = client.get("/api/today?city=Lahore&date=2026-12-06")
    check("API today returns 200", response.status_code == 200)
    data = response.get_json()
    check(
        "API today has six times",
        set(data["times"]) == {"fajr", "sunrise", "dhuhr", "asr", "maghrib", "isha"},
    )
    order = ["fajr", "sunrise", "dhuhr", "asr", "maghrib", "isha"]
    minutes = [data["times"][name]["minutes"] for name in order]
    check("API today times are ordered", minutes == sorted(minutes))
    check(
        "API today Fajr for Lahore is 5:21-5:22 AM",
        320 <= data["times"]["fajr"]["minutes"] <= 323,
        f'{data["times"]["fajr"]["12h"]}',
    )
    check("API today includes the Hijri date", "AH" in data["hijri"])
    check("API today includes Qibla 260.4", data["qibla"]["bearing"] == 260.4)

    response = client.get("/api/month?city=Lahore&year=2026&month=12")
    check("API month returns 200", response.status_code == 200)
    check("API month has 31 days", len(response.get_json()["days"]) == 31)

    response = client.get("/api/qibla?lat=31.5204&lon=74.3587")
    check("API qibla returns 200", response.status_code == 200)
    check(
        "API qibla bearing is 260.4",
        response.get_json()["bearing_degrees"] == 260.4,
    )

    check("API qibla without parameters is 400", client.get("/api/qibla").status_code == 400)
    check("API today with a bad date is 400", client.get("/api/today?date=nope").status_code == 400)
    check(
        "API month with month 13 is 400",
        client.get("/api/month?year=2026&month=13").status_code == 400,
    )

    response = client.get("/today")
    check(
        "security header X-Content-Type-Options is nosniff",
        response.headers.get("X-Content-Type-Options") == "nosniff",
    )
    check(
        "security header X-Frame-Options is SAMEORIGIN",
        response.headers.get("X-Frame-Options") == "SAMEORIGIN",
    )
    check(
        "security header Referrer-Policy is set",
        response.headers.get("Referrer-Policy") == "no-referrer-when-downgrading",
    )

    failed = [name for name, passed, _ in checks if not passed]
    print(f"\n{len(checks) - len(failed)}/{len(checks)} checks passed.")
    if failed:
        print("Failed:", ", ".join(failed))
        return 1
    print("Smoke test passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
