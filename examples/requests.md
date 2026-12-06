# Example requests

Every response in this folder was captured live from the app — run the
commands below against a running server and you will get the same numbers
(times move with the date, of course). All times are computed, never stored.

## Today's times for Lahore

```bash
curl "http://127.0.0.1:5000/api/today?city=Lahore&date=2026-12-06"
```

See `sample_today.json`. With the Dawat-e-Islami method:

```bash
curl "http://127.0.0.1:5000/api/today?city=Lahore&date=2026-12-06&method=dawat_e_islami"
```

See `sample_today_dawateislami.json`. Notice Fajr moves a minute earlier
(5:21 AM instead of 5:22 AM) and Asr two minutes later (3:24 PM instead of
3:22 PM) — the Majlis-e-Tauqeet safety margins.

## A full month for Lahore

```bash
curl "http://127.0.0.1:5000/api/month?city=Lahore&year=2026&month=12"
```

See `sample_month.json` (first three days shown; the live response has all
31 days). Other cities work the same way, for example `city=Karachi` or
`city=Islamabad`.

## Qibla direction for Lahore

```bash
curl "http://127.0.0.1:5000/api/qibla?lat=31.5204&lon=74.3587"
```

See `sample_qibla.json`: a bearing of 260.4 degrees from true north
(West, 9.6 degrees south of due west) and a distance of 3,598 km to Makkah.

## Pages

- http://127.0.0.1:5000/ — home page
- http://127.0.0.1:5000/today — today's times with a live countdown
- http://127.0.0.1:5000/today?city=Karachi — today's times for Karachi
- http://127.0.0.1:5000/timetable?city=Lahore&year=2026&month=12 — December 2026
- http://127.0.0.1:5000/print?city=Lahore&year=2026&month=12 — print-friendly version
- http://127.0.0.1:5000/cities — pick a city or enter custom coordinates
- http://127.0.0.1:5000/settings — calculation method, Asr school, adjustments
