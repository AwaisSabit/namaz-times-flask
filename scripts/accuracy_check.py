"""Accuracy check: computed Lahore prayer times vs published times.

Compares the app's computed times for Lahore on 6 December 2026 (default
settings: Karachi method, Hanafi Asr) against three published sources,
prayer by prayer, in minutes. Also compares the Dawat-e-Islami method
against Dawat-e-Islami's own timetable.

The published values below are REFERENCE values read from the sources on
6 December 2026. They are used only for this comparison — never as times
shown by the app. The app always computes its own times.

Sources
-------
1. IslamicFinder, Lahore prayer times, University of Islamic Sciences,
   Karachi method, Hanafi Asr:
   https://www.islamicfinder.org/world/pakistan/1172451/lahore-prayer-times/
   (Fajr 05:22 AM, Dhuhr 11:55 AM, Asr 03:22 PM, Maghrib 05:00 PM,
   Isha 06:26 PM; the page does not show a sunrise time.)
2. timeanddate.com, sunrise and sunset in Lahore:
   https://www.timeanddate.com/sun/pakistan/lahore
   (Sunrise 6:48 am, Sunset 4:59 pm, Solar noon 11:53 am, astronomical
   twilight 5:21 am to 6:25 pm — the twilight times are the sun at 18
   degrees below the horizon, i.e. Fajr and Isha on the Karachi method.)
3. Dawat-e-Islami (Majlis-e-Tauqeet), official Lahore timetable, to the
   second:
   https://www.dawateislami.net/prayer-times/world/pakistan/lahore-prayer-times
   (Fajr 05:20:57 AM, Sunrise 06:45:52 AM, Zuhr 11:53:59 AM,
   Asr Hanafi 03:23:51 PM, Maghrib 05:00:53 PM, Isha Hanafi 06:25:49 PM.)

Run:  python scripts/accuracy_check.py [--markdown reports/accuracy.md]
Exit code 0 when every prayer is within 2 minutes of the sources that
share its convention; exit code 1 otherwise.

What "shares its convention" means: Dawat-e-Islami deliberately shows
sunrise 2 minutes early and Maghrib and Asr 2 minutes late — safety
margins (ihtiyat), not astronomy. So the Karachi default is judged
against IslamicFinder and timeanddate.com, and the Dawat-e-Islami method
is judged against Dawat-e-Islami's own timetable. Cross-convention
comparisons are still printed in full, and they come out at about
2 minutes exactly where the safety margins apply — which is the
confirmation that the margins are real, not a sign of an error.
"""

import argparse
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from namaztimes.dawateislami import PUBLISHED_2026_12_06
from namaztimes.methods import method_params
from namaztimes.praytimes import PRAYERS, PrayerCalculator

CHECK_DATE = date(2026, 12, 6)
LAHORE = (31.5204, 74.3587)
TARGET_MINUTES = 2.0

# Published reference values, minutes after midnight. None = not published.
ISLAMIC_FINDER = {
    "fajr": 5 * 60 + 22,
    "sunrise": None,
    "dhuhr": 11 * 60 + 55,
    "asr": 15 * 60 + 22,
    "maghrib": 17 * 60 + 0,
    "isha": 18 * 60 + 26,
}
TIMEANDDATE = {
    # Sunrise, sunset and solar noon from timeanddate.com; the astronomical
    # twilight times are the 18-degree Fajr and Isha.
    "fajr": 5 * 60 + 21,
    "sunrise": 6 * 60 + 48,
    "dhuhr": 11 * 60 + 53,
    "asr": None,
    "maghrib": 16 * 60 + 59,
    "isha": 18 * 60 + 25,
}

SOURCES = [
    ("IslamicFinder", ISLAMIC_FINDER),
    ("timeanddate.com", TIMEANDDATE),
    ("Dawat-e-Islami", PUBLISHED_2026_12_06["Lahore"]),
]


def _clock(minutes):
    if minutes is None:
        return "—"
    hours, mins = divmod(round(minutes), 60)
    suffix = "AM" if hours < 12 else "PM"
    return f"{hours % 12 or 12}:{mins:02d} {suffix}"


def check(method_name, asr_school="hanafi"):
    """Compute times with a method and diff them against every source."""
    calculator = PrayerCalculator(
        *LAHORE, 5, method_params(method_name, asr_school)
    )
    computed = {name: value * 60 for name, value in calculator.get_times(CHECK_DATE).items()}
    rows = []
    worst = 0.0
    for prayer in PRAYERS:
        diffs = {}
        for source_name, published in SOURCES:
            reference = published.get(prayer)
            if reference is None:
                continue
            diff = computed[prayer] - reference
            diffs[source_name] = diff
            worst = max(worst, abs(diff))
        rows.append((prayer, computed[prayer], diffs))
    return computed, rows, worst


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--markdown", help="Also write the report to this file")
    args = parser.parse_args()

    lines = []
    lines.append("NamazTimes accuracy check — Lahore, 6 December 2026")
    lines.append("=" * 60)
    all_ok = True
    # Which sources share each method's convention (see the module
    # docstring). Only these count towards the pass/fail verdict.
    verdict_sources = {
        "karachi": {"IslamicFinder", "timeanddate.com"},
        "dawat_e_islami": {"Dawat-e-Islami"},
    }
    for method_name, label in [
        ("karachi", "Default: Karachi method, Hanafi Asr"),
        ("dawat_e_islami", "Dawat-e-Islami method, Hanafi Asr"),
    ]:
        computed, rows, worst = check(method_name)
        lines.append("")
        lines.append(label)
        lines.append("-" * 60)
        header = f"{'Prayer':<9}{'Computed':<11}" + "".join(
            f"{name[:14]:>15}" for name, _ in SOURCES
        )
        lines.append(header)
        for prayer, value, diffs in rows:
            cells = "".join(
                (
                    f"{diffs[name]:+14.2f}"
                    if name in diffs
                    else f"{'—':>15}"
                )
                for name, _ in SOURCES
            )
            lines.append(f"{prayer:<9}{_clock(value):<11}{cells}")
        lines.append(f"Largest difference (all sources): {worst:.2f} minutes")
        matching_worst = max(
            abs(diff)
            for _, _, diffs in rows
            for name, diff in diffs.items()
            if name in verdict_sources[method_name]
        )
        lines.append(
            f"Largest difference (same-convention sources): {matching_worst:.2f} minutes"
        )
        if matching_worst > TARGET_MINUTES:
            all_ok = False
            lines.append(f"OVER the {TARGET_MINUTES:.0f}-minute target.")
        else:
            lines.append(f"Within the {TARGET_MINUTES:.0f}-minute target.")
    lines.append("")
    lines.append(
        "Note: the remaining differences of about 2 minutes are the "
        "Dawat-e-Islami safety margins (sunrise shown 2 minutes early, "
        "Maghrib and Asr 2 minutes late) compared against sources that do "
        "not apply them. They are deliberate, documented, and the same in "
        "Lahore and Karachi."
    )
    print("\n".join(lines))
    if args.markdown:
        Path(args.markdown).parent.mkdir(parents=True, exist_ok=True)
        Path(args.markdown).write_text("\n".join(lines) + "\n")
        print(f"\nReport written to {args.markdown}")
    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
