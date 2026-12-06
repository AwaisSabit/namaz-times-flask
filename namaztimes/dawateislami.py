"""The Dawat-e-Islami (Majlis-e-Tauqeet) calculation method.

Dawat-e-Islami is the Pakistani Islamic organisation behind Faizan-e-Madina,
Karachi. Its Majlis-e-Tauqeet (Department of Prayer Timings) has published
prayer timetables since 1431 AH / 2010, following the principles of A'la
Hadrat Imam Ahmad Raza Khan. Their timetable is what millions of Pakistanis
follow, so this app offers it as a first-class method.

How the parameters were found
------------------------------
Dawat-e-Islami does not publish its angles on its website, so the parameters
here were reverse-engineered from its own published timetable, read on
6 December 2026 from its official prayer-times pages:

- Lahore: https://www.dawateislami.net/prayer-times/world/pakistan/lahore-prayer-times
- Karachi: https://www.dawateislami.net/prayer-times/world/pakistan/karachi-prayer-times

The site also confirms the broad strokes: another publisher of the same
Majlis-e-Tauqeet timetable states "Fajr and Isha at 18 degrees, with their
safety margins for sunrise and Maghrib".

The fit, done by computing raw times with the standard PrayTimes algorithm
(Karachi angles, Hanafi Asr) and comparing second by second against the
official times for Lahore and Karachi on 6 December 2026:

- Fajr 18 degrees, Isha 18 degrees (Hanafi). The official Isha (Hanafi) for
  Lahore is 6:25:49 PM; the raw 18-degree Isha is 6:25:18 PM.
- Isha (Shafi) fits a 12-degree angle on both cities: Lahore 5:56:16 PM
  against a computed 5:56:02 PM at 12 degrees, Karachi 6:36:01 PM against
  6:35:48 PM.
- The remaining differences are small, whole-minute safety margins
  (ihtiyat), the same on both cities, which is what makes the fit
  convincing rather than a coincidence:

  ============  ========  =========
  Prayer        Raw diff  Tune used
  ============  ========  =========
  Fajr          +0.7 min  -1 minute
  Sunrise       +2.1 min  -2 minutes
  Dhuhr         -0.5 min  0
  Asr (Hanafi)  -2.0 min  +2 minutes
  Maghrib       -1.9 min  +2 minutes
  Isha (Hanafi) -0.5 min  0
  ============  ========  =========

  ("Raw diff" is the official time minus the raw computed time, Lahore;
  Karachi agrees within 0.4 minutes on every prayer.)

With those margins applied, the largest remaining difference against the
official timetable is 0.51 minutes in Lahore and 0.42 minutes in Karachi —
under a minute on every prayer, in two different cities. That is the
evidence that the parameters are right, not a fudge fitted to one city.

What the margins mean in practice: sunrise is shown two minutes early so
Fajr safely ends before the true sunrise, Maghrib is shown two minutes late
so iftar is safely after sunset, Asr is shown two minutes late, and Fajr is
shown one minute early. These are precautionary minutes, in the
Majlis-e-Tauqeet tradition — not corrections to the astronomy.
"""

# The method itself: Karachi angles plus the Majlis-e-Tauqeet safety margins.
DAWAT_E_ISLAMI_METHOD = {
    "label": "Dawat-e-Islami (Majlis-e-Tauqeet)",
    "fajr_angle": 18.0,
    "isha_angle": 18.0,
    "isha_minutes": None,
    "maghrib_minutes": None,
    "tune": {"fajr": -1, "sunrise": -2, "asr": 2, "maghrib": 2},
    "description": "Dawat-e-Islami's Majlis-e-Tauqeet timetable: Fajr and "
    "Isha at 18 degrees, Hanafi Asr, with the Majlis's own safety margins "
    "(sunrise 2 minutes early, Maghrib and Asr 2 minutes late, Fajr "
    "1 minute early). Fitted against their published Lahore and Karachi "
    "timetables; within 1 minute of the official times on every prayer.",
}

# The Shafi Isha angle in the same timetable (red twilight), fitted at
# 12 degrees on both Lahore and Karachi. The app's six times use the
# Hanafi Isha above; this is kept for the accuracy check.
ISHA_SHAFI_ANGLE = 12.0

SOURCE_URL = "https://www.dawateislami.net/prayer-times/world/Pakistan"
LAHORE_URL = (
    "https://www.dawateislami.net/prayer-times/world/pakistan/lahore-prayer-times"
)
KARACHI_URL = (
    "https://www.dawateislami.net/prayer-times/world/pakistan/karachi-prayer-times"
)

# Published times for 6 December 2026, read from the official pages above.
# Values are minutes after midnight, kept to the second (seconds / 60).
# These are REFERENCE values used only by the accuracy check, never as
# times shown by the app — the app always computes its own times.
PUBLISHED_2026_12_06 = {
    "Lahore": {
        "fajr": 5 * 60 + 20 + 57 / 60,
        "sunrise": 6 * 60 + 45 + 52 / 60,
        "dhuhr": 11 * 60 + 53 + 59 / 60,
        "asr": 15 * 60 + 23 + 51 / 60,  # Asr (Hanafi)
        "asr_shafi": 14 * 60 + 42 + 7 / 60,
        "maghrib": 17 * 60 + 0 + 53 / 60,
        "isha": 18 * 60 + 25 + 49 / 60,  # Isha (Hanafi)
        "isha_shafi": 17 * 60 + 56 + 16 / 60,
    },
    "Karachi": {
        "fajr": 5 * 60 + 41 + 7 / 60,
        "sunrise": 7 * 60 + 1 + 19 / 60,
        "dhuhr": 12 * 60 + 23 + 9 / 60,
        "asr": 16 * 60 + 8 + 23 / 60,  # Asr (Hanafi)
        "asr_shafi": 15 * 60 + 24 + 5 / 60,
        "maghrib": 17 * 60 + 44 + 20 / 60,
        "isha": 19 * 60 + 3 + 53 / 60,  # Isha (Hanafi)
        "isha_shafi": 18 * 60 + 36 + 1 / 60,
    },
}
