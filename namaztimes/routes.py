"""Web views for NamazTimes."""

from flask import Blueprint, render_template

bp = Blueprint("main", __name__)


@bp.route("/")
def home():
    """Home page: what the app is and where to go next."""
    return render_template("home.html")
