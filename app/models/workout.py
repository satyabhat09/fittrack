"""Workout model — a single workout session, manual or synced from Strava."""
from datetime import datetime, timezone

from app.extensions import db


class Workout(db.Model):
    __tablename__ = "workouts"
    __table_args__ = (
        # Composite index: dashboard queries always filter by user + date range
        db.Index("ix_workouts_user_date", "user_id", "workout_date"),
        db.UniqueConstraint("source", "external_id", name="uq_workout_source_external_id"),
    )

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)

    name = db.Column(db.String(150), nullable=False)
    workout_date = db.Column(db.Date, nullable=False, index=True)
    duration_minutes = db.Column(db.Integer, nullable=False, default=0)
    notes = db.Column(db.Text, nullable=True)

    # 'manual' (user-entered) or 'strava' (synced)
    source = db.Column(db.String(20), nullable=False, default="manual")
    external_id = db.Column(db.String(64), nullable=True)  # Strava activity ID when synced

    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    exercise_logs = db.relationship(
        "ExerciseLog", backref="workout", lazy="select", cascade="all, delete-orphan"
    )

    def to_dict(self, include_exercises=False):
        data = {
            "id": self.id,
            "name": self.name,
            "workout_date": self.workout_date.isoformat(),
            "duration_minutes": self.duration_minutes,
            "notes": self.notes,
            "source": self.source,
        }
        if include_exercises:
            data["exercises"] = [e.to_dict() for e in self.exercise_logs]
        return data

    def __repr__(self):
        return f"<Workout {self.name} on {self.workout_date}>"
