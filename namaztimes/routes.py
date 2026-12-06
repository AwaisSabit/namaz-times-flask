"""Web views for NamazTimes."""

from datetime import date, datetime, time, timedelta

from flask import Blueprint, redirect, render_template, request, session, url_for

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


@bp.route("/cities", methods=["GET", "POST"])
def cities():
    """City picker and custom location form.

    Choosing a city (or entering custom coordinates) saves the location
    in the session and takes the visitor to today's times.
    """
    from .cities import CITIES, city_names

    error = None
    if request.method == "POST":
        form = request.form
        if "city" in form:
            city = get_city(form["city"])
            if city:
                session["location"] = city
                return redirect(url_for("main.today"))
            error = "Unknown city. Please pick one from the list."
        else:
            try:
                latitude = float(form.get("latitude", ""))
                longitude = float(form.get("longitude", ""))
                timezone = float(form.get("timezone", "5"))
                name = (form.get("name") or "Custom location").strip() or "Custom location"
                if not -90 <= latitude <= 90:
                    raise ValueError("Latitude must be between -90 and 90.")
                if not -180 <= longitude <= 180:
                    raise ValueError("Longitude must be between -180 and 180.")
                if not -12 <= timezone <= 14:
                    raise ValueError("Timezone must be between -12 and +14.")
            except (TypeError, ValueError) as exc:
                error = str(exc) or "Please enter numbers for latitude, longitude and timezone."
            else:
                session["location"] = {
                    "name": name,
                    "latitude": latitude,
                    "longitude": longitude,
                    "timezone": timezone,
                }
                return redirect(url_for("main.today"))
    current = get_location(session, request.args)
    return render_template(
        "cities.html",
        cities=CITIES,
        city_names=city_names(),
        current=current,
        error=error,
    )


@bp.route("/settings", methods=["GET", "POST"])
def settings():
    """Settings page: method, Asr school, tune, high-latitude method.

    Choices are saved in a cookie for a year. The Dawat-e-Islami method
    is listed first: it is the timetable most Pakistani users follow.
    """
    from flask import make_response

    from .methods import ASR_SCHOOLS, HIGH_LATITUDE_METHODS, method_choices

    current = get_settings(request)
    if request.method == "POST":
        form = request.form
        method = form.get("method") or current["method"]
        asr_school = form.get("asr_school") or current["asr_school"]
        high_latitude = form.get("high_latitude") or current["high_latitude"]
        if method not in dict(method_choices()):
            method = current["method"]
        if asr_school not in ASR_SCHOOLS:
            asr_school = current["asr_school"]
        if high_latitude not in HIGH_LATITUDE_METHODS:
            high_latitude = current["high_latitude"]
        tune = {}
        for name in PRAYERS:
            try:
                value = int(form.get(f"tune_{name}", 0) or 0)
            except ValueError:
                value = 0
            value = max(-30, min(30, value))
            if value:
                tune[name] = value
        new_settings = {
            "method": method,
            "asr_school": asr_school,
            "high_latitude": high_latitude,
            "tune": tune,
        }
        from .settings import settings_cookie_value

        response = make_response(redirect(url_for("main.today")))
        response.set_cookie(
            "namaztimes_settings",
            settings_cookie_value(new_settings),
            max_age=365 * 24 * 3600,
            httponly=True,
            samesite="Lax",
        )
        return response
    return render_template(
        "settings.html",
        settings=current,
        method_choices=method_choices(),
        asr_schools=ASR_SCHOOLS,
        high_latitude_methods=HIGH_LATITUDE_METHODS,
    )


@bp.route("/print")
def print_timetable():
    """Print-friendly monthly timetable: no navigation, print stylesheet."""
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
            }
        )
    return render_template(
        "print.html",
        location=location,
        settings=settings,
        method_description=describe_method(settings["method"]),
        month_name=date(year, month, 1).strftime("%B %Y"),
        rows=rows,
    )


def _api_settings(request):
    """Settings for an API call: query parameters win, cookie fills gaps."""
    settings = get_settings(request)
    if request.args.get("method"):
        settings = dict(settings, method=request.args["method"])
    if request.args.get("asr"):
        settings = dict(settings, asr_school=request.args["asr"])
    return settings


def _times_payload(calculator, on_date):
    times = calculator.get_times(on_date)
    return {
        name: {
            "12h": format_time(times[name]),
            "24h": (
                None
                if times[name] is None
                else f"{int(times[name] // 1):02d}:{int(times[name] * 60 % 60):02d}"
            ),
            "minutes": None if times[name] is None else round(times[name] * 60, 2),
        }
        for name in PRAYERS
    }


@bp.route("/api/today")
def api_today():
    """JSON API: today's (or a given date's) prayer times for a city."""
    from flask import jsonify

    settings = _api_settings(request)
    location = get_location(session, request.args)
    date_arg = request.args.get("date")
    if date_arg:
        try:
            year, month, day = (int(part) for part in date_arg.split("-"))
            on_date = date(year, month, day)
        except (ValueError, TypeError):
            return jsonify({"error": "date must be YYYY-MM-DD"}), 400
    else:
        on_date = date.today()
    calculator = _calculator(location, settings)
    return jsonify(
        {
            "city": location["name"],
            "latitude": location["latitude"],
            "longitude": location["longitude"],
            "timezone": location["timezone"],
            "date": on_date.isoformat(),
            "hijri": format_hijri(on_date),
            "method": settings["method"],
            "asr_school": settings["asr_school"],
            "times": _times_payload(calculator, on_date),
            "qibla": qibla_description(location["latitude"], location["longitude"]),
        }
    )


@bp.route("/api/month")
def api_month():
    """JSON API: a full month of prayer times for a city."""
    from flask import jsonify

    settings = _api_settings(request)
    location = get_location(session, request.args)
    today = date.today()
    try:
        year = int(request.args.get("year", today.year))
        month = int(request.args.get("month", today.month))
    except ValueError:
        return jsonify({"error": "year and month must be numbers"}), 400
    if not 1 <= month <= 12 or not 2000 <= year <= 2100:
        return jsonify({"error": "year must be 2000-2100 and month 1-12"}), 400
    calculator = _calculator(location, settings)
    days = []
    for day_date, times in calculator.get_month(year, month):
        days.append(
            {
                "date": day_date.isoformat(),
                "hijri": format_hijri(day_date),
                "times": {
                    name: format_time(times[name]) for name in PRAYERS
                },
            }
        )
    return jsonify(
        {
            "city": location["name"],
            "year": year,
            "month": month,
            "method": settings["method"],
            "asr_school": settings["asr_school"],
            "days": days,
        }
    )


@bp.route("/api/qibla")
def api_qibla():
    """JSON API: Qibla bearing and distance for a latitude/longitude."""
    from flask import jsonify

    try:
        latitude = float(request.args["lat"])
        longitude = float(request.args["lon"])
    except (KeyError, TypeError, ValueError):
        return jsonify({"error": "lat and lon query parameters are required"}), 400
    if not -90 <= latitude <= 90 or not -180 <= longitude <= 180:
        return jsonify({"error": "lat must be -90..90 and lon -180..180"}), 400
    result = qibla_description(latitude, longitude)
    return jsonify(
        {
            "latitude": latitude,
            "longitude": longitude,
            "bearing_degrees": result["bearing"],
            "direction": result["direction"],
            "distance_km": result["distance_km"],
        }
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
