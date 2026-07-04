"""Dashboard — real aggregate stats."""
from datetime import date, timedelta
from flask import render_template, redirect, url_for
from flask_login import login_required, current_user
from sqlalchemy import func
from app.blueprints.dashboard import dashboard_bp
from app.extensions import db
from app.models.workout import Workout
from app.models.nutrition_log import NutritionLog


@dashboard_bp.route("/")
def root():
    return redirect(url_for("dashboard.index") if current_user.is_authenticated else url_for("auth.login"))


@dashboard_bp.route("/dashboard")
@login_required
def index():
    today = date.today()
    thirty_ago = today - timedelta(days=30)
    seven_ago  = today - timedelta(days=7)

    total_workouts     = current_user.workouts.count()
    workouts_this_week = current_user.workouts.filter(Workout.workout_date >= seven_ago).count()
    workouts_this_month= current_user.workouts.filter(Workout.workout_date >= thirty_ago).count()

    total_minutes = int(db.session.query(func.sum(Workout.duration_minutes))
        .filter(Workout.user_id == current_user.id, Workout.workout_date >= thirty_ago).scalar() or 0)

    calories_today = int(db.session.query(func.sum(NutritionLog.calories))
        .filter(NutritionLog.user_id == current_user.id, NutritionLog.log_date == today).scalar() or 0)

    recent_workouts = current_user.workouts.order_by(Workout.workout_date.desc()).limit(6).all()

    return render_template("dashboard/index.html",
        has_strava=current_user.strava_token is not None,
        total_workouts=total_workouts,
        workouts_this_week=workouts_this_week,
        workouts_this_month=workouts_this_month,
        total_minutes=total_minutes,
        calories_today=calories_today,
        recent_workouts=recent_workouts,
    )
