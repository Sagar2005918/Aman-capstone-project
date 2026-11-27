from flask import Flask, jsonify, render_template, request
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST
from .database import list_events, register_attendee, initialize_database
import logging
import os
import time

REQUESTS = Counter("eventhub_http_requests_total", "HTTP requests", ["method", "endpoint", "status"])
LATENCY = Histogram("eventhub_http_request_duration_seconds", "Request duration", ["endpoint"])

def create_app(test_config=None):
    app = Flask(__name__)
    app.config.update(SECRET_KEY=os.getenv("FLASK_SECRET_KEY", "local-demo-only"), JSON_SORT_KEYS=False)
    if test_config:
        app.config.update(test_config)
    logging.basicConfig(level=os.getenv("LOG_LEVEL", "INFO"), format="%(asctime)s %(levelname)s %(message)s")

    @app.before_request
    def start_timer():
        request._started_at = time.perf_counter()

    @app.after_request
    def record_request(response):
        endpoint = request.endpoint or "unknown"
        REQUESTS.labels(request.method, endpoint, str(response.status_code)).inc()
        LATENCY.labels(endpoint).observe(time.perf_counter() - getattr(request, "_started_at", time.perf_counter()))
        app.logger.info("request method=%s path=%s status=%s", request.method, request.path, response.status_code)
        return response

    @app.get("/")
    def index():
        try:
            events = list_events()
        except Exception:
            app.logger.exception("Could not load events")
            events = []
        return render_template("index.html", events=events, message=request.args.get("message"))

    @app.get("/api/events")
    def api_events():
        return jsonify(list_events())

    @app.post("/api/register")
    def register():
        data = request.get_json(silent=True) or request.form
        name, email, event_id = (str(data.get(k, "")).strip() for k in ("name", "email", "event_id"))
        if not name or len(name) > 80 or "@" not in email or len(email) > 160 or not event_id.isdigit():
            return jsonify(error="Enter a name, valid email, and event."), 400
        try:
            register_attendee(int(event_id), name, email)
        except ValueError as exc:
            return jsonify(error=str(exc)), 409
        except Exception:
            app.logger.exception("Registration failed")
            return jsonify(error="Registration could not be saved."), 503
        if request.is_json:
            return jsonify(message="Registration confirmed."), 201
        return ("Registration confirmed. <a href='/'>Back to events</a>", 201)

    @app.get("/health/live")
    def live():
        return jsonify(status="alive"), 200

    @app.get("/health/ready")
    def ready():
        try:
            list_events(limit=1)
            return jsonify(status="ready"), 200
        except Exception:
            return jsonify(status="not-ready"), 503

    @app.get("/api/version")
    def version():
        return jsonify(app="campus-event-hub", version=os.getenv("APP_VERSION", "dev"), student="Aman", roll_no="2301010180")

    @app.get("/metrics")
    def metrics():
        return generate_latest(), 200, {"Content-Type": CONTENT_TYPE_LATEST}

    with app.app_context():
        if os.getenv("AUTO_INIT_DB", "true").lower() == "true" and not app.config.get("TESTING"):
            try:
                initialize_database()
            except Exception:
                app.logger.warning("Database is not ready during startup; readiness probe will retry")
    return app
