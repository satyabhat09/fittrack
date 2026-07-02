"""
Configuration classes for FitTrack.

Loads everything from environment variables — never hardcode secrets.
Use .env locally (via python-dotenv) and Render's environment settings in production.
"""
import os
from datetime import timedelta

basedir = os.path.abspath(os.path.dirname(os.path.dirname(__file__)))


class Config:
    """Base config shared by all environments."""

    SECRET_KEY = os.environ.get("SECRET_KEY")
    if not SECRET_KEY:
        raise RuntimeError(
            "SECRET_KEY environment variable is not set. "
            "Generate one with: python -c 'import secrets; print(secrets.token_hex(32))'"
        )

    # --- Database ---
    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL", "").replace(
        "postgres://", "postgresql://", 1
    ) or f"sqlite:///{os.path.join(basedir, 'fittrack_dev.db')}"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {
        "pool_pre_ping": True,   # Avoids stale-connection errors after idle periods
        "pool_recycle": 280,     # Render Postgres free tier closes idle conns ~5 min
    }

    # --- Redis (cache + rate limiting) ---
    REDIS_URL = os.environ.get("REDIS_URL", "redis://localhost:6379/0")

    # --- Sessions / Cookies ---
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    PERMANENT_SESSION_LIFETIME = timedelta(days=14)

    # --- External APIs ---
    EXERCISEDB_API_KEY = os.environ.get("EXERCISEDB_API_KEY")
    EXERCISEDB_HOST = os.environ.get("EXERCISEDB_HOST", "exercisedb.p.rapidapi.com")

    NUTRITIONIX_APP_ID = os.environ.get("NUTRITIONIX_APP_ID")
    NUTRITIONIX_API_KEY = os.environ.get("NUTRITIONIX_API_KEY")

    STRAVA_CLIENT_ID = os.environ.get("STRAVA_CLIENT_ID")
    STRAVA_CLIENT_SECRET = os.environ.get("STRAVA_CLIENT_SECRET")
    STRAVA_REDIRECT_URI = os.environ.get("STRAVA_REDIRECT_URI")

    OPENWEATHER_API_KEY = os.environ.get("OPENWEATHER_API_KEY")

    # --- Encryption key for tokens stored at rest (Strava tokens) ---
    TOKEN_ENCRYPTION_KEY = os.environ.get("TOKEN_ENCRYPTION_KEY")

    # --- Rate limiting defaults ---
    RATELIMIT_DEFAULT = "200 per day, 50 per hour"
    RATELIMIT_STORAGE_URI = REDIS_URL


class DevelopmentConfig(Config):
    DEBUG = True
    SQLALCHEMY_ECHO = False


class TestingConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    WTF_CSRF_ENABLED = False
    RATELIMIT_ENABLED = False


class ProductionConfig(Config):
    DEBUG = False
    SESSION_COOKIE_SECURE = True  # HTTPS only — Render terminates TLS at the edge


config_by_name = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
}
