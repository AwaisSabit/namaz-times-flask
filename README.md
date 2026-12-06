# NamazTimes

Real prayer times for Pakistan, computed live from the position of the sun.

NamazTimes is a small Flask web app. Every time it shows is calculated on the
spot with the standard PrayTimes solar algorithm — solar declination and the
equation of time from the Julian day, then hour angles for each prayer. There
are no stored timetables and no sample times anywhere in the app. Pick a
Pakistani city (or enter any latitude and longitude), pick a calculation
method, and the app works out Fajr, Sunrise, Dhuhr, Asr, Maghrib and Isha for
that place and date.

The default is the method Pakistan follows: University of Islamic Sciences,
Karachi (Fajr and Isha at 18 degrees below the horizon) with Hanafi Asr. A
Dawat-e-Islami (Majlis-e-Tauqeet) method is also built in, fitted against
Dawat-e-Islami's own published timetable for Lahore and Karachi.

## Features

- Today page with all six times, the current prayer highlighted, a live
  countdown to the next prayer, the Hijri date and the Qibla direction.
- Monthly timetable for any city, with month navigation and a print-friendly
  version.
- 18 Pakistani cities with real coordinates, plus a custom location form.
- Settings for calculation method, Asr school, per-prayer minute adjustments
  and high-latitude adjustment, saved in a cookie.
- JSON API: `/api/today`, `/api/month` and `/api/qibla`.
- Hijri date converter (Kuwaiti tabular algorithm) and Qibla calculator
  (great-circle bearing to the Kaaba).
- An accuracy report (`reports/accuracy.md`) that compares the computed times
  for Lahore against published times from IslamicFinder, timeanddate.com and
  Dawat-e-Islami, prayer by prayer, in minutes.

## Accuracy

The computed times for Lahore on 6 December 2026 were checked against three
published sources. See `reports/accuracy.md` for the full comparison. Every
prayer is within 2 minutes of the same-convention published times (worst
case 1.51 minutes, Dhuhr against IslamicFinder); the Dawat-e-Islami method
matches Dawat-e-Islami's own timetable to within 1 minute on every prayer.
The remaining differences of about 2 minutes against Dawat-e-Islami's
timetable on Sunrise, Asr and Maghrib are Dawat-e-Islami's own safety
margins, which the Dawat-e-Islami method reproduces.

The Hijri date shown is the calculated (tabular) date. The real month start
depends on moon sighting, so it can differ by a day.

## Run it

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python run.py
```

Then open http://127.0.0.1:5000 in a browser.

## Tests

```bash
pip install -r requirements-dev.txt
python -m pytest -q
python scripts/smoke_test.py
```

`scripts/smoke_test.py` checks every page and API endpoint end to end.
`SECURITY.md` is the production security review.

## Calculation methods

Karachi (default), Dawat-e-Islami (Majlis-e-Tauqeet), Muslim World League,
Islamic Society of North America, Egyptian General Authority, Umm al-Qura,
Diyanet, Kuwait, Qatar, Singapore, Union of Islamic Organisations of France,
Russia and Moonsighting Committee. Asr: Standard (Shafi'i, Maliki, Hanbali)
or Hanafi (default).

Built as part of a 30-day portfolio challenge, Nov–Dec 2026.
