"""
Strava OAuth service.

Handles the OAuth code exchange, token refresh, and activity sync.
Token refresh logic is centralized here so every caller automatically
gets a valid access token without duplicating expiry checks.
"""
from datetime import datetime, timezone, timedelta

import requests
from flask import current_app

from app.extensions import db
from app.models.strava_token import StravaToken
from app.models.workout import Workout

TOKEN_URL = "https://www.strava.com/oauth/token"
ACTIVITIES_URL = "https://www.strava.com/api/v3/athlete/activities"
TIMEOUT_SECONDS = 8


class StravaError(Exception):
    pass


def exchange_code_for_token(user, code):
    """Called once, right after the OAuth redirect callback with ?code=..."""
    try:
        resp = requests.post(
            TOKEN_URL,
            data={
                "client_id": current_app.config["STRAVA_CLIENT_ID"],
                "client_secret": current_app.config["STRAVA_CLIENT_SECRET"],
                "code": code,
                "grant_type": "authorization_code",
            },
            timeout=TIMEOUT_SECONDS,
        )
        resp.raise_for_status()
    except requests.RequestException as exc:
        raise StravaError("Failed to connect to Strava. Please try again.") from exc

    payload = resp.json()
    token = user.strava_token or StravaToken(user_id=user.id)
    token.access_token = payload["access_token"]
    token.refresh_token = payload["refresh_token"]
    token.expires_at = datetime.fromtimestamp(payload["expires_at"], tz=timezone.utc)
    token.strava_athlete_id = str(payload["athlete"]["id"])

    db.session.add(token)
    db.session.commit()
    return token


def _refresh_if_needed(token):
    if not token.is_expired():
        return token

    try:
        resp = requests.post(
            TOKEN_URL,
            data={
                "client_id": current_app.config["STRAVA_CLIENT_ID"],
                "client_secret": current_app.config["STRAVA_CLIENT_SECRET"],
                "grant_type": "refresh_token",
                "refresh_token": token.refresh_token,
            },
            timeout=TIMEOUT_SECONDS,
        )
        resp.raise_for_status()
    except requests.RequestException as exc:
        raise StravaError("Failed to refresh Strava token.") from exc

    payload = resp.json()
    token.access_token = payload["access_token"]
    token.refresh_token = payload["refresh_token"]
    token.expires_at = datetime.fromtimestamp(payload["expires_at"], tz=timezone.utc)
    db.session.commit()
    return token


def sync_recent_activities(user, days_back=30):
    """
    Pull recent Strava activities into the workouts table.
    Idempotent: relies on the (source, external_id) unique constraint on Workout,
    so re-running this never creates duplicates.
    """
    token = user.strava_token
    if token is None:
        raise StravaError("No Strava account connected.")

    token = _refresh_if_needed(token)
    after_ts = int((datetime.now(timezone.utc) - timedelta(days=days_back)).timestamp())

    try:
        resp = requests.get(
            ACTIVITIES_URL,
            headers={"Authorization": f"Bearer {token.access_token}"},
            params={"after": after_ts, "per_page": 50},
            timeout=TIMEOUT_SECONDS,
        )
        resp.raise_for_status()
    except requests.RequestException as exc:
        raise StravaError("Failed to fetch Strava activities.") from exc

    activities = resp.json()
    created = 0
    for act in activities:
        exists = Workout.query.filter_by(
            source="strava", external_id=str(act["id"])
        ).first()
        if exists:
            continue

        workout = Workout(
            user_id=user.id,
            name=act.get("name", "Strava Activity"),
            workout_date=datetime.fromisoformat(
                act["start_date_local"].replace("Z", "+00:00")
            ).date(),
            duration_minutes=round(act.get("moving_time", 0) / 60),
            source="strava",
            external_id=str(act["id"]),
        )
        db.session.add(workout)
        created += 1

    db.session.commit()
    return created
