"""ExerciseLog model — individual exercise entries within a workout."""
from datetime import datetime, timezone

from app.extensions import db


class ExerciseLog(db.Model):
    __tablename__ = "exercise_logs"

    id = db.Column(db.Integer, primary_key=True)
    workout_id = db.Column(
        db.Integer, db.ForeignKey("workouts.id", ondelete="CASCADE"), nullable=False, index=True
    )

    exercise_db_id = db.Column(db.String(64), nullable=True)  # ExerciseDB external id
    exercise_name = db.Column(db.String(150), nullable=False)

    sets = db.Column(db.Integer, nullable=False, default=0)
    reps = db.Column(db.Integer, nullable=False, default=0)
    weight_kg = db.Column(db.Numeric(6, 2), nullable=True)  # Numeric, not Float — no drift

    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    def to_dict(self):
        return {
            "id": self.id,
            "exercise_name": self.exercise_name,
            "exercise_db_id": self.exercise_db_id,
            "sets": self.sets,
            "reps": self.reps,
            "weight_kg": float(self.weight_kg) if self.weight_kg is not None else None,
        }
