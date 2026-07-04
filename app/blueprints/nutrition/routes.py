"""Nutrition page routes."""
from datetime import date, timedelta
from flask import render_template, request
from flask_login import login_required, current_user
from app.blueprints.nutrition import nutrition_bp
from app.models.nutrition_log import NutritionLog


@nutrition_bp.route("/")
@login_required
def index():
    log_date_str = request.args.get("date")
    today = date.today()
    log_date = date.fromisoformat(log_date_str) if log_date_str else today

    logs = (
        current_user.nutrition_logs.filter_by(log_date=log_date)
        .order_by(NutritionLog.meal_type, NutritionLog.created_at).all()
    )

    # Group by meal type
    meals = {"breakfast": [], "lunch": [], "dinner": [], "snack": []}
    for log in logs:
        meals.get(log.meal_type, meals["snack"]).append(log)

    totals = {
        "calories":  sum(float(l.calories)        for l in logs),
        "protein_g": sum(float(l.protein_g  or 0) for l in logs),
        "carbs_g":   sum(float(l.carbs_g    or 0) for l in logs),
        "fat_g":     sum(float(l.fat_g      or 0) for l in logs),
    }

    goal = current_user.daily_calorie_goal or 2000

    return render_template(
        "nutrition/index.html",
        meals=meals, totals=totals, log_date=log_date,
        today=today, timedelta=timedelta,
        calorie_goal=goal,
    )
