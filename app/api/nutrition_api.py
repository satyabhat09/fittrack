"""Nutrition JSON API (v1) — food search via Nutritionix + CRUD on nutrition logs."""
from datetime import datetime

from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user

from app.extensions import db, limiter
from app.models.nutrition_log import NutritionLog
from app.services import nutritionix_service

nutrition_api_bp = Blueprint("nutrition_api", __name__)

VALID_MEAL_TYPES = {"breakfast", "lunch", "dinner", "snack"}


@nutrition_api_bp.route("/search", methods=["GET"])
@login_required
@limiter.limit("30 per minute")
def search_food():
    query = request.args.get("q", "").strip()
    if len(query) < 2:
        return jsonify(error="q must be at least 2 characters"), 400

    try:
        results = nutritionix_service.search_food_instant(query)
        return jsonify(results=results)
    except nutritionix_service.NutritionixError as exc:
        return jsonify(error=str(exc)), 502


@nutrition_api_bp.route("/lookup", methods=["POST"])
@login_required
@limiter.limit("20 per minute")
def lookup_food():
    """Natural-language nutrient lookup, e.g. '2 eggs and toast'."""
    data = request.get_json(silent=True) or {}
    query = (data.get("query") or "").strip()
    if not query:
        return jsonify(error="query is required"), 400

    try:
        items = nutritionix_service.natural_language_lookup(query)
        return jsonify(items=items)
    except nutritionix_service.NutritionixError as exc:
        return jsonify(error=str(exc)), 502


@nutrition_api_bp.route("", methods=["POST"])
@login_required
def create_log():
    data = request.get_json(silent=True) or {}

    food_name = (data.get("food_name") or "").strip()
    log_date_str = data.get("log_date")
    meal_type = data.get("meal_type", "snack")

    if not food_name or not log_date_str:
        return jsonify(error="food_name and log_date are required"), 400
    if meal_type not in VALID_MEAL_TYPES:
        return jsonify(error=f"meal_type must be one of {sorted(VALID_MEAL_TYPES)}"), 400

    try:
        log_date = datetime.strptime(log_date_str, "%Y-%m-%d").date()
    except ValueError:
        return jsonify(error="log_date must be YYYY-MM-DD"), 400

    log = NutritionLog(
        user_id=current_user.id,
        log_date=log_date,
        food_name=food_name,
        nutritionix_food_id=data.get("nutritionix_food_id"),
        calories=data.get("calories") or 0,
        protein_g=data.get("protein_g"),
        carbs_g=data.get("carbs_g"),
        fat_g=data.get("fat_g"),
        meal_type=meal_type,
    )
    db.session.add(log)
    db.session.commit()
    return jsonify(log.to_dict()), 201


@nutrition_api_bp.route("/<int:log_id>", methods=["DELETE"])
@login_required
def delete_log(log_id):
    log = current_user.nutrition_logs.filter_by(id=log_id).first()
    if log is None:
        return jsonify(error="Log not found"), 404

    db.session.delete(log)
    db.session.commit()
    return jsonify(success=True)


@nutrition_api_bp.route("/summary", methods=["GET"])
@login_required
def summary():
    """14-day calorie trend for dashboard chart."""
    from sqlalchemy import func
    from datetime import timedelta, date
    start = date.today() - timedelta(days=13)
    rows = (
        db.session.query(NutritionLog.log_date, func.sum(NutritionLog.calories))
        .filter(NutritionLog.user_id == current_user.id, NutritionLog.log_date >= start)
        .group_by(NutritionLog.log_date)
        .order_by(NutritionLog.log_date)
        .all()
    )
    return jsonify(
        labels=[r[0].isoformat() for r in rows],
        totals=[float(r[1]) for r in rows],
    )
