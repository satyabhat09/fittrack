"""User model — auth identity + profile + relationships."""
from datetime import datetime, timezone

from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

from app.extensions import db


class User(UserMixin, db.Model):
    __tablename__ = "users"

    id           = db.Column(db.Integer, primary_key=True)
    email        = db.Column(db.String(255), unique=True, nullable=False, index=True)
    username     = db.Column(db.String(80),  unique=True, nullable=False, index=True)
    password_hash= db.Column(db.String(255), nullable=False)

    # Profile fields (all nullable — filled in after registration)
    display_name = db.Column(db.String(120), nullable=True)
    bio          = db.Column(db.Text,        nullable=True)
    avatar_url   = db.Column(db.String(512), nullable=True)
    height_cm    = db.Column(db.Numeric(5,1),nullable=True)
    weight_kg    = db.Column(db.Numeric(5,1),nullable=True)
    age          = db.Column(db.Integer,     nullable=True)
    fitness_goal = db.Column(db.String(30),  nullable=True)  # weight_loss / muscle_gain / maintenance / endurance
    daily_calorie_goal = db.Column(db.Integer, nullable=True, default=2000)
    weekly_workout_goal= db.Column(db.Integer, nullable=True, default=4)
    dark_mode    = db.Column(db.Boolean, default=False)

    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc),
                           onupdate=lambda: datetime.now(timezone.utc))

    workouts = db.relationship("Workout",      backref="user", lazy="dynamic", cascade="all, delete-orphan")
    nutrition_logs = db.relationship("NutritionLog", backref="user", lazy="dynamic", cascade="all, delete-orphan")
    strava_token   = db.relationship("StravaToken",  backref="user", uselist=False, cascade="all, delete-orphan")

    def set_password(self, raw): self.password_hash = generate_password_hash(raw)
    def check_password(self, raw): return check_password_hash(self.password_hash, raw)

    @property
    def bmi(self):
        if self.height_cm and self.weight_kg:
            h = float(self.height_cm) / 100
            return round(float(self.weight_kg) / (h * h), 1)
        return None

    @property
    def name(self):
        return self.display_name or self.username

    @property
    def initials(self):
        n = self.name
        parts = n.split()
        if len(parts) >= 2:
            return (parts[0][0] + parts[-1][0]).upper()
        return n[:2].upper()

    def to_dict(self):
        return {
            "id": self.id, "email": self.email, "username": self.username,
            "display_name": self.display_name, "fitness_goal": self.fitness_goal,
            "daily_calorie_goal": self.daily_calorie_goal,
            "created_at": self.created_at.isoformat(),
        }

    def __repr__(self): return f"<User {self.username}>"
