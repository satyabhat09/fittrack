"""NutritionLog model — a single logged food item for a user on a given day."""
from datetime import datetime, timezone

from app.extensions import db


class NutritionLog(db.Model):
    __tablename__ = "nutrition_logs"
    __table_args__ = (
        db.Index("ix_nutrition_user_date", "user_id", "log_date"),
    )

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)

    log_date = db.Column(db.Date, nullable=False, index=True)
    nutritionix_food_id = db.Column(db.String(64), nullable=True)
    food_name = db.Column(db.String(200), nullable=False)

    calories = db.Column(db.Numeric(7, 2), nullable=False, default=0)
    protein_g = db.Column(db.Numeric(6, 2), nullable=True)
    carbs_g = db.Column(db.Numeric(6, 2), nullable=True)
    fat_g = db.Column(db.Numeric(6, 2), nullable=True)

    meal_type = db.Column(db.String(20), nullable=False, default="snack")
    # meal_type in: breakfast, lunch, dinner, snack

    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    def to_dict(self):
        return {
            "id": self.id,
            "log_date": self.log_date.isoformat(),
            "food_name": self.food_name,
            "calories": float(self.calories),
            "protein_g": float(self.protein_g) if self.protein_g is not None else None,
            "carbs_g": float(self.carbs_g) if self.carbs_g is not None else None,
            "fat_g": float(self.fat_g) if self.fat_g is not None else None,
            "meal_type": self.meal_type,
        }
