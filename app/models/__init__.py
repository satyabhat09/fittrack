"""
Import all models here so Flask-Migrate's autogenerate can discover them
via `from app.models import *` style detection, and so `flask shell` has
them available without manual imports.
"""
from app.models.user import User
from app.models.workout import Workout
from app.models.exercise_log import ExerciseLog
from app.models.nutrition_log import NutritionLog
from app.models.strava_token import StravaToken

__all__ = ["User", "Workout", "ExerciseLog", "NutritionLog", "StravaToken"]
