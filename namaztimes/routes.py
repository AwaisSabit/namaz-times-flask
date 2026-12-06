"""Web views for NamazTimes."""

from datetime import date, datetime, time, timedelta

from flask import Blueprint, render_template, request, session

from .cities import get_city
from .hijri import format_hijri
from .methods import describe_method, method_params
from .praytimes import PRAYERS, PrayerCalculator, format_time
from .qibla import qibla_description
from .settings import current_and_next, get_location, get_settings

bp = Blueprint("main", __name__)

PRAYER_LABELS = {
    "fajr": "Fajr",
    "sunrise": "Sunrise",
    "dhuhr": "Dhuhr",
    "asr": "Asr",
    "maghrib": "Maghrib",
    "isha": "Isha",
}


def _calculator(location, settings):
    params = method_params(
        settings["method"],
        settings["asr_school"],
        tune=settings.get("tune"),
        high_latitude=settings.get("high_latitude", "angle_based"),
    )
    return PrayerCalculator(
        location["latitude"], location["longitude"], location["timezone"], params
    )


def _today_context(location, settings, on_date):
    """Shared context for pages that show one day of times."""
    calculator = _calculator(location, settings)
    times = calculator.get_times(on_date)
    return {
        "location": location,
        "settings": settings,
        "method_description": describe_method(settings["method"]),
        "calculator": calculator,
        "times": times,
        "formatted": {name: format_time(times[name]) for name in PRAYERS},
        "hijri": format_hijri(on_date),
        "qibla": qibla_description(location["latitude"], location["longitude"]),
        "date": on_date,
    }


@bp.route("/")
def home():
    """Home page: what the app is and where to go next."""
    return render_template("home.html")


@bp.route("/timetable")
def timetable():
    """Monthly timetable: every day of a month, all six times."""
    settings = get_settings(request)
    location = get_location(session, request.args)
    today = date.today()
    try:
        year = int(request.args.get("year", today.year))
        month = int(request.args.get("month", today.month))
    except ValueError:
        year, month = today.year, today.month
    if not 1 <= month <= 12:
        month = today.month
    if not 2000 <= year <= 2100:
        year = today.year
    calculator = _calculator(location, settings)
    rows = []
    for day_date, times in calculator.get_month(year, month):
        rows.append(
            {
                "date": day_date,
                "hijri": format_hijri(day_date, short=True),
                "formatted": {name: format_time(times[name]) for name in PRAYERS},
                "is_today": day_date == today,
            }
        )
    previous_month = (date(year, month, 1) - timedelta(days=1)).replace(day=1)
    if month == 12:
        next_month = date(year + 1, 1, 1)
    else:
        next_month = date(year, month + 1, 1)
    return render_template(
        "timetable.html",
        location=location,
        settings=settings,
        method_description=describe_method(settings["method"]),
        year=year,
        month=month,
        month_name=date(year, month, 1).strftime("%B %Y"),
        rows=rows,
        previous_month=previous_month,
        next_month=next_month,
    )


@bp.route("/today")
def today():
    """Today page: all six times, countdown, Hijri date and Qibla."""
    settings = get_settings(request)
    location = get_location(session, request.args)
    on_date = date.today()
    context = _today_context(location, settings, on_date)

    # The clock the visitor sees is their own; the countdown is computed
    # in the browser from the next prayer's local time, so the server only
    # needs to say which prayer is next and when it is.
    now = datetime.now()
    now_hours = now.hour + now.minute / 60.0 + now.second / 3600.0
    current, next_prayer = current_and_next(context["times"], now_hours)
    next_time = None
    next_date = on_date
    if next_prayer is None:
        # After Isha: the next prayer is tomorrow's Fajr.
        next_prayer = "fajr"
        next_date = on_date + timedelta(days=1)
        next_time = _calculator(location, settings).get_times(next_date)["fajr"]
    else:
        next_time = context["times"][next_prayer]
    next_datetime = datetime.combine(next_date, time(0, 0)) + timedelta(
        hours=next_time
    )
    context.update(
        {
            "current_prayer": current,
            "next_prayer": next_prayer,
            "next_datetime": next_datetime.isoformat(timespec="seconds"),
            "now_hours": now_hours,
        }
    )
    return render_template("today.html", **context)
