"""
StravaToken model — OAuth credentials for syncing Strava activities.

Tokens are encrypted at rest using Fernet (symmetric encryption) so that a
database leak alone doesn't hand over live Strava access. The encryption key
(TOKEN_ENCRYPTION_KEY) lives only in environment variables, never in code or DB.
"""
from datetime import datetime, timezone

from cryptography.fernet import Fernet
from flask import current_app

from app.extensions import db


def _get_fernet():
    key = current_app.config["TOKEN_ENCRYPTION_KEY"]
    if not key:
        raise RuntimeError("TOKEN_ENCRYPTION_KEY is not configured")
    return Fernet(key.encode() if isinstance(key, str) else key)


class StravaToken(db.Model):
    __tablename__ = "strava_tokens"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer, db.ForeignKey("users.id"), nullable=False, unique=True, index=True
    )

    _access_token = db.Column("access_token", db.String(512), nullable=False)
    _refresh_token = db.Column("refresh_token", db.String(512), nullable=False)
    expires_at = db.Column(db.DateTime, nullable=False)
    strava_athlete_id = db.Column(db.String(64), nullable=False)

    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    @property
    def access_token(self):
        return _get_fernet().decrypt(self._access_token.encode()).decode()

    @access_token.setter
    def access_token(self, value):
        self._access_token = _get_fernet().encrypt(value.encode()).decode()

    @property
    def refresh_token(self):
        return _get_fernet().decrypt(self._refresh_token.encode()).decode()

    @refresh_token.setter
    def refresh_token(self, value):
        self._refresh_token = _get_fernet().encrypt(value.encode()).decode()

    def is_expired(self):
        return datetime.now(timezone.utc) >= self.expires_at.replace(tzinfo=timezone.utc)
