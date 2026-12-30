import hmac
import os
from pathlib import Path

from flask import Flask, jsonify, request, send_from_directory

from server import db
from server.validation import CATEGORIES, validate_contact, validate_ride

ROOT = Path(__file__).resolve().parent.parent
PUBLIC_FILES = {
    "index.html",
    "trasy.html",
    "dokumentacja.html",
    "api-docs.js",
    "styles.css",
    "main.js",
    "trasy.js",
    "config.js",
}
PUBLIC_DIRS = {"img", "video", "vendor"}


def create_app(test_config=None):
    app = Flask(__name__, static_folder=None)
    app.config["DATABASE"] = os.environ.get(
        "DATABASE_PATH", str(ROOT / "data" / "ostrymoto.db")
    )
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-only-change-me")
    app.config["ADMIN_TOKEN"] = os.environ.get("ADMIN_TOKEN", "")
    if test_config:
        app.config.update(test_config)

    db.init_db(app.config["DATABASE"])

    @app.after_request
    def set_security_headers(response):
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "no-referrer"
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; "
            "img-src 'self' data:; "
            "media-src 'self'; "
            "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; "
            "font-src https://fonts.gstatic.com; "
            "script-src 'self' 'unsafe-eval'; "
            "connect-src 'self'; "
            "frame-ancestors 'none'"
        )
        return response

    def admin_denied():
        expected = str(app.config.get("ADMIN_TOKEN") or "")
        given = request.headers.get("X-Admin-Token", "")
        if expected and hmac.compare_digest(given, expected):
            return None
        return jsonify({"error": "Brak uprawnień do zmiany dziennika."}), 401

    @app.get("/api/health")
    def health():
        return jsonify({"status": "ok"})

    @app.get("/api/rides")
    def rides_list():
        cat = request.args.get("cat", "").strip()
        sort = request.args.get("sort", "id").strip() or "id"
        if cat and cat not in CATEGORIES:
            return jsonify({"error": "Nieznana kategoria."}), 400
        if sort not in db.SORTS:
            return jsonify({"error": "Nieznane sortowanie."}), 400
        rides = db.list_rides(app.config["DATABASE"], cat or None, sort)
        return jsonify(rides)

    @app.get("/api/stats")
    def rides_stats():
        return jsonify(db.ride_stats(app.config["DATABASE"]))

    @app.get("/api/rides/<int:ride_id>")
    def rides_get(ride_id):
        ride = db.get_ride(app.config["DATABASE"], ride_id)
        if ride is None:
            return jsonify({"error": "Nie ma takiego wyjazdu."}), 404
        return jsonify(ride)

    @app.post("/api/rides")
    def rides_create():
        denied = admin_denied()
        if denied:
            return denied
        errors, ride = validate_ride(request.get_json(silent=True))
        if errors:
            return jsonify({"errors": errors}), 400
        created = db.create_ride(app.config["DATABASE"], ride)
        return jsonify(created), 201

    @app.put("/api/rides/<int:ride_id>")
    def rides_update(ride_id):
        denied = admin_denied()
        if denied:
            return denied
        errors, ride = validate_ride(request.get_json(silent=True))
        if errors:
            return jsonify({"errors": errors}), 400
        updated = db.update_ride(app.config["DATABASE"], ride_id, ride)
        if updated is None:
            return jsonify({"error": "Nie ma takiego wyjazdu."}), 404
        return jsonify(updated)

    @app.delete("/api/rides/<int:ride_id>")
    def rides_delete(ride_id):
        denied = admin_denied()
        if denied:
            return denied
        deleted = db.delete_ride(app.config["DATABASE"], ride_id)
        if not deleted:
            return jsonify({"error": "Nie ma takiego wyjazdu."}), 404
        return "", 204

    @app.post("/api/contact")
    def contact_create():
        errors, message = validate_contact(request.get_json(silent=True))
        if errors:
            return jsonify({"errors": errors}), 400
        message_id = db.create_message(app.config["DATABASE"], message)
        return jsonify({"id": message_id, "name": message["name"]}), 201

    @app.get("/api/messages")
    def messages_list():
        denied = admin_denied()
        if denied:
            return denied
        return jsonify(db.list_messages(app.config["DATABASE"]))

    @app.get("/")
    def home():
        return send_from_directory(ROOT, "index.html")

    @app.get("/trasy")
    def trasy_page():
        return send_from_directory(ROOT, "trasy.html")

    @app.get("/dokumentacja")
    def docs_page():
        return send_from_directory(ROOT, "dokumentacja.html")

    @app.get("/<path:filename>")
    def public_file(filename):
        first = filename.split("/", 1)[0]
        if filename in PUBLIC_FILES or first in PUBLIC_DIRS:
            return send_from_directory(ROOT, filename)
        return jsonify({"error": "Nie znaleziono."}), 404

    return app
