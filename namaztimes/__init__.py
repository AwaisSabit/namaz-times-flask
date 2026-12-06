"""NamazTimes — real prayer times for Pakistan, computed from the sun.

The app factory lives here. Views live in :mod:`namaztimes.routes` and the
calculation code in :mod:`namaztimes.praytimes` and friends. Times are
computed on every request; nothing is stored in a database.
"""

import os

from flask import Flask

__version__ = "1.0.0"


def create_app():
    """Create and configure the Flask application."""
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.environ.get(
        "NAMAZTIMES_SECRET_KEY", "dev-key-change-me-in-production"
    )
    app.config["SESSION_COOKIE_HTTPONLY"] = True
    app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

    from .routes import bp

    app.register_blueprint(bp)

    @app.after_request
    def add_security_headers(response):
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "SAMEORIGIN"
        response.headers["Referrer-Policy"] = "no-referrer-when-downgrading"
        return response

    return app
