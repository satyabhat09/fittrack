"""
Application factory for FitTrack.

Using the factory pattern (instead of a global `app = Flask(__name__)`) means:
- Tests can spin up isolated app instances with TestingConfig
- No circular imports between blueprints/models/extensions
- Multiple instances can run in the same process (useful for workers)
"""
import os
import logging
from flask import Flask, jsonify

from app.config import config_by_name
from app.extensions import db, migrate, login_manager, cache, limiter


def create_app(config_name=None):
    config_name = config_name or os.environ.get("FLASK_ENV", "development")

    app = Flask(__name__)
    app.config.from_object(config_by_name[config_name])

    _init_extensions(app)
    _register_blueprints(app)
    _register_health_check(app)
    _register_error_handlers(app)
    _configure_logging(app)

    return app


def _init_extensions(app):
    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    cache.init_app(
        app,
        config={"CACHE_TYPE": "RedisCache", "CACHE_REDIS_URL": app.config["REDIS_URL"]},
    )
    limiter.init_app(app)


def _register_health_check(app):
    @app.route("/healthz")
    def healthz():
        """Used by Render's health check to know the app is alive."""
        return {"status": "ok"}, 200


def _register_blueprints(app):
    from app.blueprints.auth import auth_bp
    from app.blueprints.dashboard import dashboard_bp
    from app.blueprints.workouts import workouts_bp
    from app.blueprints.nutrition import nutrition_bp
    from app.blueprints.integrations import integrations_bp
    from app.api.workouts_api import workouts_api_bp
    from app.api.nutrition_api import nutrition_api_bp
    from app.blueprints.profile import profile_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(workouts_bp)
    app.register_blueprint(nutrition_bp)
    app.register_blueprint(integrations_bp)
    app.register_blueprint(profile_bp)
    app.register_blueprint(workouts_api_bp, url_prefix="/api/v1/workouts")
    app.register_blueprint(nutrition_api_bp, url_prefix="/api/v1/nutrition")


def _register_error_handlers(app):
    @app.errorhandler(404)
    def not_found(e):
        if _wants_json():
            return jsonify(error="Resource not found"), 404
        from flask import render_template
        return render_template("errors/404.html"), 404

    @app.errorhandler(500)
    def server_error(e):
        app.logger.exception("Unhandled server error")
        if _wants_json():
            return jsonify(error="Internal server error"), 500
        from flask import render_template
        return render_template("errors/500.html"), 500

    @app.errorhandler(429)
    def rate_limited(e):
        return jsonify(error="Rate limit exceeded. Please slow down."), 429


def _wants_json():
    from flask import request
    return request.path.startswith("/api/")


def _configure_logging(app):
    if not app.debug and not app.testing:
        handler = logging.StreamHandler()
        handler.setLevel(logging.INFO)
        formatter = logging.Formatter(
            "%(asctime)s %(levelname)s %(name)s: %(message)s"
        )
        handler.setFormatter(formatter)
        app.logger.addHandler(handler)
        app.logger.setLevel(logging.INFO)


# Required by Flask-Login: tells it how to load a user from the session
from app.extensions import login_manager  # noqa: E402


@login_manager.user_loader
def load_user(user_id):
    from app.models.user import User
    return User.query.get(int(user_id))
