"""
Workouts JSON API (v1).

Consumed by frontend JS via fetch(). Kept separate from the page-rendering
blueprint so the API can evolve independently (versioning, mobile clients, etc.)
"""
from datetime import datetime

from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user

from app.extensions import db, limiter
from app.models.workout import Workout
from app.models.exercise_log import ExerciseLog
from app.services import exercisedb_service

workouts_api_bp = Blueprint("workouts_api", __name__)


@workouts_api_bp.route("", methods=["GET"])
@login_required
def list_workouts():
    page = request.args.get("page", 1, type=int)
    per_page = min(request.args.get("per_page", 20, type=int), 100)  # cap to prevent abuse

    pagination = (
        current_user.workouts.order_by(Workout.workout_date.desc())
        .paginate(page=page, per_page=per_page, error_out=False)
    )
    return jsonify(
        {
            "items": [w.to_dict() for w in pagination.items],
            "page": pagination.page,
            "total_pages": pagination.pages,
            "total_items": pagination.total,
        }
    )


@workouts_api_bp.route("", methods=["POST"])
@login_required
def create_workout():
    data = request.get_json(silent=True) or {}

    name = (data.get("name") or "").strip()
    workout_date_str = data.get("workout_date")
    if not name or not workout_date_str:
        return jsonify(error="name and workout_date are required"), 400

    try:
        workout_date = datetime.strptime(workout_date_str, "%Y-%m-%d").date()
    except ValueError:
        return jsonify(error="workout_date must be YYYY-MM-DD"), 400

    workout = Workout(
        user_id=current_user.id,
        name=name,
        workout_date=workout_date,
        duration_minutes=int(data.get("duration_minutes") or 0),
        notes=data.get("notes"),
        source="manual",
    )
    db.session.add(workout)
    db.session.flush()  # get workout.id before adding exercises

    for ex in data.get("exercises", []):
        if not ex.get("exercise_name"):
            continue
        db.session.add(
            ExerciseLog(
                workout_id=workout.id,
                exercise_db_id=ex.get("exercise_db_id"),
                exercise_name=ex["exercise_name"],
                sets=int(ex.get("sets") or 0),
                reps=int(ex.get("reps") or 0),
                weight_kg=ex.get("weight_kg"),
            )
        )

    db.session.commit()
    return jsonify(workout.to_dict(include_exercises=True)), 201


@workouts_api_bp.route("/<int:workout_id>", methods=["GET"])
@login_required
def get_workout(workout_id):
    workout = current_user.workouts.filter_by(id=workout_id).first()
    if workout is None:
        return jsonify(error="Workout not found"), 404
    return jsonify(workout.to_dict(include_exercises=True))


@workouts_api_bp.route("/<int:workout_id>", methods=["DELETE"])
@login_required
def delete_workout(workout_id):
    workout = current_user.workouts.filter_by(id=workout_id).first()
    if workout is None:
        return jsonify(error="Workout not found"), 404

    db.session.delete(workout)
    db.session.commit()
    return jsonify(success=True)


@workouts_api_bp.route("/exercise-search", methods=["GET"])
@login_required
@limiter.limit("30 per minute")  # protect the upstream ExerciseDB quota
def exercise_search():
    query = request.args.get("q", "").strip()
    if len(query) < 2:
        return jsonify(error="q must be at least 2 characters"), 400

    try:
        results = exercisedb_service.search_exercises(query)
        return jsonify(results=results)
    except exercisedb_service.ExerciseDBError as exc:
        return jsonify(error=str(exc)), 502


@workouts_api_bp.route("/summary", methods=["GET"])
@login_required
def summary():
    """Aggregate data for the dashboard Chart.js widgets: workouts per day, last 30 days."""
    from sqlalchemy import func
    from datetime import timedelta, date

    start = date.today() - timedelta(days=30)
    rows = (
        db.session.query(Workout.workout_date, func.count(Workout.id))
        .filter(Workout.user_id == current_user.id, Workout.workout_date >= start)
        .group_by(Workout.workout_date)
        .order_by(Workout.workout_date)
        .all()
    )
    return jsonify(
        labels=[r[0].isoformat() for r in rows],
        counts=[r[1] for r in rows],
    )
