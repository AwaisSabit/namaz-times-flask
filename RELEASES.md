# Release notes

## 1.0.0 — 6 December 2026

The first release of NamazTimes: real prayer times for Pakistan, computed
live from the sun's position. No stored timetables, no sample times — every
time on every page is calculated on the spot with the standard PrayTimes
solar algorithm (pure Python, standard library only).

### What's in it

- **Prayer times** for any place and date: Fajr, Sunrise, Dhuhr, Asr,
  Maghrib and Isha, in 12-hour format, with the current prayer highlighted
  and a live countdown to the next prayer.
- **13 calculation methods**, including Karachi (the default for Pakistan),
  Muslim World League, ISNA, Egyptian, Umm al-Qura, Diyanet, Kuwait, Qatar,
  Singapore, France, Russia and Moonsighting Committee — plus a
  **Dawat-e-Islami (Majlis-e-Tauqeet)** method, fitted against
  Dawat-e-Islami's own published timetable for Lahore and Karachi and
  matching it to within 1 minute on every prayer.
- **Asr schools:** Standard (Shafi'i, Maliki, Hanbali) and Hanafi
  (the default, as Pakistan is predominantly Hanafi).
- **18 Pakistani cities** with real coordinates, plus a custom location
  form for anywhere in the world. Settings (method, Asr school, minute
  adjustments, high-latitude method) persist in a cookie; the city
  persists in the session.
- **Monthly timetable** with month navigation and a print-friendly version.
- **Hijri date** (Kuwaiti tabular algorithm), shown on the today page and
  the timetable, with the honest note that the real month start depends on
  moon sighting and can differ by a day.
- **Qibla direction and distance** (great-circle bearing to the Kaaba):
  Lahore 260.4°, 3,598 km.
- **JSON API:** `/api/today`, `/api/month`, `/api/qibla`.
- **High-latitude handling** (Angle Based, One Seventh, Midnight), so
  northern locations keep working in summer and winter.

### Accuracy

Checked against three published sources for Lahore, 6 December 2026 —
IslamicFinder, timeanddate.com and Dawat-e-Islami's official timetable.
The full comparison is in `reports/accuracy.md`. The Karachi default is
within 2 minutes of every same-convention source on every prayer (worst
case 1.51 minutes); the Dawat-e-Islami method matches Dawat-e-Islami's
timetable to within 1 minute on every prayer, in Lahore and in Karachi.
The ~2-minute differences against Dawat-e-Islami's timetable on Sunrise,
Asr and Maghrib are Dawat-e-Islami's own safety margins, which the method
reproduces — not calculation errors.

### Tests and checks

- 60 unit and view tests, all passing (`python -m pytest -q`).
- 30-check smoke test covering every page, API endpoint and security
  header (`python scripts/smoke_test.py`).
- Production security review in `SECURITY.md`: secret key from the
  environment, `HttpOnly`/`SameSite=Lax` cookies, security headers,
  validated inputs, no secrets in the repository.

### Known limitations

- The Hijri date is the calculated (tabular) date and can differ by a day
  from the locally announced date.
- Dawat-e-Islami also publishes Dahwa-e-Kubra (mid-morning); it is not
  shown yet.
- At extreme latitudes (polar day and polar night) the times are
  approximations: sunrise and sunset are borrowed from the nearest date
  on which the sun rises and sets.
