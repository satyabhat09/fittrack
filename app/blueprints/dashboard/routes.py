"""Dashboard — passes real aggregate stats to the template."""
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
    if current_user.is_authenticated:
        return redirect(url_for("dashboard.index"))
    return redirect(url_for("auth.login"))


@dashboard_bp.route("/dashboard")
@login_required
def index():
    today = date.today()
    thirty_days_ago = today - timedelta(days=30)
    seven_days_ago  = today - timedelta(days=7)

    # Workout counts
    total_workouts = current_user.workouts.count()
    workouts_this_month = current_user.workouts.filter(
        Workout.workout_date >= thirty_days_ago
    ).count()
    workouts_this_week = current_user.workouts.filter(
        Workout.workout_date >= seven_days_ago
    ).count()

    # Total minutes this month
    total_minutes_row = db.session.query(
        func.sum(Workout.duration_minutes)
    ).filter(
        Workout.user_id == current_user.id,
        Workout.workout_date >= thirty_days_ago
    ).scalar()
    total_minutes = int(total_minutes_row or 0)

    # Calories today
    cal_today_row = db.session.query(
        func.sum(NutritionLog.calories)
    ).filter(
        NutritionLog.user_id == current_user.id,
        NutritionLog.log_date == today
    ).scalar()
    calories_today = int(cal_today_row or 0)

    # Recent workouts (last 5 for the dashboard feed)
    recent_workouts = (
        current_user.workouts
        .order_by(Workout.workout_date.desc())
        .limit(5).all()
    )

    return render_template(
        "dashboard/index.html",
        has_strava=current_user.strava_token is not None,
        total_workouts=total_workouts,
        workouts_this_week=workouts_this_week,
        workouts_this_month=workouts_this_month,
        total_minutes=total_minutes,
        calories_today=calories_today,
        recent_workouts=recent_workouts,
    )
