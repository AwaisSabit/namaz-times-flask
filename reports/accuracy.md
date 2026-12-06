# Accuracy report — NamazTimes

**Checked on:** 6 December 2026
**Place and date checked:** Lahore (31.5204° N, 74.3587° E), 6 December 2026
**Default settings checked:** Karachi method (Fajr and Isha at 18°), Hanafi Asr
**Also checked:** Dawat-e-Islami method (Majlis-e-Tauqeet), Hanafi Asr
**How to reproduce:** `python scripts/accuracy_check.py`

Every number below is real: the computed times come from the app's own solar
calculation, and the published times were read from the sources on
6 December 2026. Differences are computed minus published, in minutes, so
a negative number means the app is earlier than the published time.

## The sources

1. **IslamicFinder** — Lahore prayer times, University of Islamic Sciences,
   Karachi method, Hanafi Asr.
   https://www.islamicfinder.org/world/pakistan/1172451/lahore-prayer-times/
   Fajr 5:22 AM, Dhuhr 11:55 AM, Asr 3:22 PM, Maghrib 5:00 PM, Isha 6:26 PM.
   The page does not show a sunrise time.
2. **timeanddate.com** — sunrise and sunset in Lahore.
   https://www.timeanddate.com/sun/pakistan/lahore
   Sunrise 6:48 AM, sunset 4:59 PM, solar noon 11:53 AM, astronomical
   twilight 5:21 AM to 6:25 PM. The twilight times are the sun at 18°
   below the horizon — that is Fajr and Isha on the Karachi method.
3. **Dawat-e-Islami (Majlis-e-Tauqeet)** — official Lahore timetable, to the
   second.
   https://www.dawateislami.net/prayer-times/world/pakistan/lahore-prayer-times
   Fajr 5:20:57 AM, Sunrise 6:45:52 AM, Zuhr 11:53:59 AM, Asr (Hanafi)
   3:23:51 PM, Maghrib 5:00:53 PM, Isha (Hanafi) 6:25:49 PM.

## Default: Karachi method, Hanafi Asr

Computed times for Lahore, 6 December 2026: Fajr 5:21:40 AM, Sunrise
6:47:58 AM, Dhuhr 11:53:29 AM, Asr 3:21:50 PM, Maghrib 4:59:00 PM, Isha
6:25:18 PM.

| Prayer | Computed | IslamicFinder | timeanddate.com | Dawat-e-Islami |
| ------ | -------- | ------------: | --------------: | -------------: |
| Fajr | 5:22 AM | −0.33 | +0.67 | +0.72 |
| Sunrise | 6:48 AM | — | −0.03 | +2.11 |
| Dhuhr | 11:53 AM | −1.51 | +0.49 | −0.49 |
| Asr | 3:22 PM | −0.16 | — | −2.01 |
| Maghrib | 4:59 PM | −1.00 | 0.00 | −1.88 |
| Isha | 6:25 PM | −0.69 | +0.31 | −0.51 |

**Largest difference against the sources that share this convention
(IslamicFinder and timeanddate.com): 1.51 minutes** — Dhuhr against
IslamicFinder. Everything else is within 1 minute.

## Dawat-e-Islami method, Hanafi Asr

Computed times for Lahore, 6 December 2026: Fajr 5:20:40 AM, Sunrise
6:45:58 AM, Dhuhr 11:53:29 AM, Asr 3:23:50 PM, Maghrib 5:01:00 PM, Isha
6:25:18 PM.

| Prayer | Computed | IslamicFinder | timeanddate.com | Dawat-e-Islami |
| ------ | -------- | ------------: | --------------: | -------------: |
| Fajr | 5:21 AM | −1.33 | −0.33 | −0.28 |
| Sunrise | 6:46 AM | — | −2.03 | +0.11 |
| Dhuhr | 11:53 AM | −1.51 | +0.49 | −0.49 |
| Asr | 3:24 PM | +1.84 | — | −0.01 |
| Maghrib | 5:01 PM | +1.00 | +2.00 | +0.12 |
| Isha | 6:25 PM | −0.69 | +0.31 | −0.51 |

**Largest difference against Dawat-e-Islami's own timetable: 0.51 minutes.**
Every prayer is within a minute of the official times.

The same method was also checked against Dawat-e-Islami's official Karachi
timetable for the same date (Fajr 5:41:07 AM, Sunrise 7:01:19 AM, Zuhr
12:23:09 PM, Asr Hanafi 4:08:23 PM, Maghrib 5:44:20 PM, Isha Hanafi
7:03:53 PM). Differences there: Fajr +0.09, Sunrise −0.18, Dhuhr −0.22,
Asr +0.42, Maghrib +0.38, Isha −0.24 — all within half a minute, in a
second city. That is what confirms the fitted safety margins are real
parameters, not a fudge fitted to Lahore alone.

## What the remaining differences are

**The ~2-minute differences are deliberate, not errors.** Dawat-e-Islami
shows sunrise 2 minutes early, and Maghrib and Asr 2 minutes late, as
safety margins (ihtiyat): Fajr ends safely before the true sunrise, and
iftar is safely after sunset. So the Karachi default differs from
Dawat-e-Islami's timetable by about 2 minutes on exactly those three
prayers (+2.11 on Sunrise, −2.01 on Asr, −1.88 on Maghrib), and the
Dawat-e-Islami method differs from timeanddate.com by the same margins
in the other direction (−2.03 on Sunrise, +2.00 on Maghrib). The margins
are part of the method and are documented in `namaztimes/dawateislami.py`.

**Dhuhr against IslamicFinder (−1.51 minutes).** IslamicFinder shows
11:55 AM while timeanddate's solar noon is 11:53 AM and Dawat-e-Islami's
Zuhr is 11:53:59 AM. The app's solar noon is 11:53:29 AM — within half a
minute of both of those. IslamicFinder is the outlier here; it appears to
round up and add a precaution to Dhuhr. No adjustment was made to the
app's Dhuhr: the solar noon is what it is, and the difference is inside
the 2-minute target.

**Rounding.** The published sources round to the minute (Dawat-e-Islami
publishes seconds). A difference of up to half a minute on any prayer can
be rounding alone. The comparisons above use the app's unrounded times,
so rounding is already accounted for.

## Verdict

- Karachi default: within 2 minutes of every same-convention source, on
  every prayer. Worst case 1.51 minutes (Dhuhr vs IslamicFinder).
- Dawat-e-Islami method: within 1 minute of Dawat-e-Islami's own
  timetable on every prayer, in Lahore and in Karachi.
- No prayer needed a fudge offset to pass. The only offsets in the app
  are Dawat-e-Islami's own documented safety margins, applied only when
  that method is selected.

## Related checks

- Qibla for Lahore: computed 260.4°, 3,598 km; published 260.3°, 3,598 km.
- Hijri date for 6 December 2026: computed 25 Jumada al-Akhirah 1448 AH
  (tabular). Some locally announced dates say the 26th — the usual
  one-day difference between the calculated calendar and moon sighting.
- 1 Ramadan 1448 AH: computed 8 February 2027, matching the published
  expected date.
