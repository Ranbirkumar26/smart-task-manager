from dotenv import load_dotenv
load_dotenv()

import os
from flask import Flask, redirect, url_for
from extensions import db, login_manager, socketio
from routes.auth import auth_bp
from routes.tasks import tasks_bp
from routes.analytics import analytics_bp
import utils.socket_events  # noqa: F401 — registers WebSocket event handlers


def create_app():
    app = Flask(__name__)

    # ── Configuration ────────────────────────────────────────────────────────
    app.config["SECRET_KEY"] = os.environ.get(
        "SECRET_KEY", "dev-secret-key-change-in-production"
    )
    app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get(
        "DATABASE_URL", "postgresql://localhost/task_manager"
    )
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    # ── Extensions ───────────────────────────────────────────────────────────
    db.init_app(app)
    login_manager.init_app(app)
    socketio.init_app(app, cors_allowed_origins="*", async_mode="gevent")

    login_manager.login_view = "auth.login"
    login_manager.login_message = "Please log in to access this page."

    # ── Blueprints ───────────────────────────────────────────────────────────
    app.register_blueprint(auth_bp, url_prefix="/auth")
    app.register_blueprint(tasks_bp, url_prefix="/api")
    app.register_blueprint(analytics_bp, url_prefix="/analytics")

    # ── Root redirect ────────────────────────────────────────────────────────
    @app.route("/")
    def index():
        return redirect(url_for("auth.login"))

    # ── Database ─────────────────────────────────────────────────────────────
    with app.app_context():
        db.create_all()

    return app


if __name__ == "__main__":
    app = create_app()
    socketio.run(app, debug=True, host="0.0.0.0", port=8080, allow_unsafe_werkzeug=True)