"""Integrations routes — Strava OAuth connect/callback, weather lookup."""
from urllib.parse import urlencode

from flask import redirect, url_for, request, flash, jsonify, current_app
from flask_login import login_required, current_user

from app.blueprints.integrations import integrations_bp
from app.services import strava_service, weather_service

STRAVA_AUTHORIZE_URL = "https://www.strava.com/oauth/authorize"


@integrations_bp.route("/strava/connect")
@login_required
def strava_connect():
    params = {
        "client_id": current_app.config["STRAVA_CLIENT_ID"],
        "redirect_uri": current_app.config["STRAVA_REDIRECT_URI"],
        "response_type": "code",
        "approval_prompt": "auto",
        "scope": "activity:read_all",
    }
    return redirect(f"{STRAVA_AUTHORIZE_URL}?{urlencode(params)}")


@integrations_bp.route("/strava/callback")
@login_required
def strava_callback():
    code = request.args.get("code")
    error = request.args.get("error")

    if error or not code:
        flash("Strava connection was cancelled or failed.", "warning")
        return redirect(url_for("dashboard.index"))

    try:
        strava_service.exchange_code_for_token(current_user, code)
        created = strava_service.sync_recent_activities(current_user)
        flash(f"Strava connected! Imported {created} recent activities.", "success")
    except strava_service.StravaError as exc:
        flash(str(exc), "danger")

    return redirect(url_for("dashboard.index"))


@integrations_bp.route("/strava/sync", methods=["POST"])
@login_required
def strava_sync():
    try:
        created = strava_service.sync_recent_activities(current_user)
        return jsonify(success=True, created=created)
    except strava_service.StravaError as exc:
        return jsonify(success=False, error=str(exc)), 502


@integrations_bp.route("/weather")
@login_required
def weather():
    lat = request.args.get("lat", type=float)
    lon = request.args.get("lon", type=float)
    if lat is None or lon is None:
        return jsonify(error="lat and lon query params are required"), 400

    try:
        data = weather_service.get_current_weather(lat, lon)
        return jsonify(data)
    except weather_service.WeatherError as exc:
        return jsonify(error=str(exc)), 502
