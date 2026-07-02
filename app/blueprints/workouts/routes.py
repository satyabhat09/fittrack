"""Workouts page routes — server-rendered pages; data mutations go through the JSON API."""
from flask import render_template
from flask_login import login_required, current_user

from app.blueprints.workouts import workouts_bp


@workouts_bp.route("/")
@login_required
def index():
    workouts = (
        current_user.workouts.order_by(_workout_date_desc()).limit(50).all()
    )
    return render_template("workouts/index.html", workouts=workouts)


def _workout_date_desc():
    from app.models.workout import Workout
    return Workout.workout_date.desc()


@workouts_bp.route("/new")
@login_required
def new():
    return render_template("workouts/new.html")
