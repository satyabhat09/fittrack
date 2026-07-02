"""
Demo data seeder for FitTrack.

Run once after flask db upgrade to populate your account with realistic
sample data so the dashboard, charts, and lists all look alive immediately.

Usage (inside venv, .env loaded):
    python seed_demo.py satya        <-- replaces with your actual username
"""
import sys
import os
from datetime import date, timedelta, timezone, datetime
import random

# Load .env manually so this script works outside flask run
from dotenv import load_dotenv
load_dotenv()

from app import create_app
from app.extensions import db
from app.models.user import User
from app.models.workout import Workout
from app.models.exercise_log import ExerciseLog
from app.models.nutrition_log import NutritionLog

app = create_app("development")

# ── Configuration ─────────────────────────────────────────────────────────────
USERNAME = sys.argv[1] if len(sys.argv) > 1 else "satya"

WORKOUT_TEMPLATES = [
    {"name": "Upper Body Strength",  "duration": 55, "exercises": [
        {"name": "Bench Press",           "sets": 4, "reps": 8,  "kg": 80},
        {"name": "Overhead Press",        "sets": 3, "reps": 10, "kg": 45},
        {"name": "Barbell Row",           "sets": 4, "reps": 8,  "kg": 70},
        {"name": "Pull Up",               "sets": 3, "reps": 8,  "kg": None},
        {"name": "Tricep Pushdown",       "sets": 3, "reps": 12, "kg": 25},
    ]},
    {"name": "Leg Day",              "duration": 65, "exercises": [
        {"name": "Back Squat",            "sets": 5, "reps": 5,  "kg": 100},
        {"name": "Romanian Deadlift",     "sets": 3, "reps": 10, "kg": 80},
        {"name": "Leg Press",             "sets": 3, "reps": 12, "kg": 120},
        {"name": "Walking Lunge",         "sets": 3, "reps": 20, "kg": 20},
        {"name": "Calf Raise",            "sets": 4, "reps": 15, "kg": 40},
    ]},
    {"name": "Push Day",             "duration": 50, "exercises": [
        {"name": "Incline Bench Press",   "sets": 4, "reps": 8,  "kg": 70},
        {"name": "Dumbbell Shoulder Press","sets": 3, "reps": 10, "kg": 22},
        {"name": "Cable Fly",             "sets": 3, "reps": 12, "kg": 15},
        {"name": "Lateral Raise",         "sets": 3, "reps": 15, "kg": 10},
        {"name": "Skull Crusher",         "sets": 3, "reps": 12, "kg": 30},
    ]},
    {"name": "Pull Day",             "duration": 50, "exercises": [
        {"name": "Deadlift",              "sets": 4, "reps": 5,  "kg": 120},
        {"name": "Lat Pulldown",          "sets": 3, "reps": 10, "kg": 60},
        {"name": "Seated Cable Row",      "sets": 3, "reps": 10, "kg": 55},
        {"name": "Face Pull",             "sets": 3, "reps": 15, "kg": 20},
        {"name": "Barbell Curl",          "sets": 3, "reps": 12, "kg": 35},
    ]},
    {"name": "Morning Run",          "duration": 35, "exercises": []},
    {"name": "HIIT Cardio",          "duration": 30, "exercises": [
        {"name": "Box Jump",              "sets": 4, "reps": 10, "kg": None},
        {"name": "Burpee",                "sets": 4, "reps": 15, "kg": None},
        {"name": "Mountain Climber",      "sets": 4, "reps": 20, "kg": None},
    ]},
    {"name": "Core & Abs",           "duration": 25, "exercises": [
        {"name": "Plank",                 "sets": 3, "reps": 1,  "kg": None},
        {"name": "Hanging Leg Raise",     "sets": 3, "reps": 12, "kg": None},
        {"name": "Cable Crunch",          "sets": 3, "reps": 15, "kg": 25},
        {"name": "Russian Twist",         "sets": 3, "reps": 20, "kg": 10},
    ]},
    {"name": "Full Body Circuit",    "duration": 60, "exercises": [
        {"name": "Goblet Squat",          "sets": 3, "reps": 12, "kg": 24},
        {"name": "Push Up",               "sets": 3, "reps": 20, "kg": None},
        {"name": "Dumbbell Row",          "sets": 3, "reps": 12, "kg": 28},
        {"name": "Hip Thrust",            "sets": 3, "reps": 12, "kg": 60},
    ]},
]

NUTRITION_TEMPLATES = [
    # Breakfast items
    [
        {"name": "Oatmeal with Berries", "type": "breakfast", "cal": 320, "p": 12, "c": 58, "f": 6},
        {"name": "Greek Yogurt",         "type": "breakfast", "cal": 130, "p": 15, "c": 9,  "f": 3},
        {"name": "Black Coffee",         "type": "breakfast", "cal": 5,   "p": 0,  "c": 1,  "f": 0},
    ],
    [
        {"name": "Scrambled Eggs (3)",   "type": "breakfast", "cal": 210, "p": 18, "c": 2,  "f": 14},
        {"name": "Whole Wheat Toast",    "type": "breakfast", "cal": 140, "p": 5,  "c": 26, "f": 2},
        {"name": "Orange Juice",         "type": "breakfast", "cal": 110, "p": 2,  "c": 26, "f": 0},
    ],
    [
        {"name": "Protein Shake",        "type": "breakfast", "cal": 180, "p": 30, "c": 8,  "f": 3},
        {"name": "Banana",               "type": "breakfast", "cal": 105, "p": 1,  "c": 27, "f": 0},
    ],
    # Lunch items
    [
        {"name": "Grilled Chicken Breast","type": "lunch",    "cal": 280, "p": 52, "c": 0,  "f": 6},
        {"name": "Brown Rice (1 cup)",   "type": "lunch",    "cal": 215, "p": 5,  "c": 45, "f": 2},
        {"name": "Steamed Broccoli",     "type": "lunch",    "cal": 55,  "p": 4,  "c": 11, "f": 1},
    ],
    [
        {"name": "Tuna Salad Wrap",      "type": "lunch",    "cal": 380, "p": 28, "c": 40, "f": 10},
        {"name": "Apple",                "type": "lunch",    "cal": 95,  "p": 0,  "c": 25, "f": 0},
        {"name": "Water",                "type": "lunch",    "cal": 0,   "p": 0,  "c": 0,  "f": 0},
    ],
    # Dinner items
    [
        {"name": "Salmon Fillet",        "type": "dinner",   "cal": 367, "p": 39, "c": 0,  "f": 22},
        {"name": "Quinoa (1 cup)",       "type": "dinner",   "cal": 222, "p": 8,  "c": 39, "f": 4},
        {"name": "Mixed Vegetables",     "type": "dinner",   "cal": 75,  "p": 3,  "c": 15, "f": 1},
    ],
    [
        {"name": "Beef Stir Fry",        "type": "dinner",   "cal": 420, "p": 35, "c": 30, "f": 18},
        {"name": "White Rice",           "type": "dinner",   "cal": 200, "p": 4,  "c": 44, "f": 0},
    ],
    # Snacks
    [
        {"name": "Almonds (30g)",        "type": "snack",    "cal": 174, "p": 6,  "c": 6,  "f": 15},
        {"name": "Protein Bar",          "type": "snack",    "cal": 210, "p": 20, "c": 22, "f": 7},
    ],
    [
        {"name": "Cottage Cheese",       "type": "snack",    "cal": 110, "p": 14, "c": 3,  "f": 5},
        {"name": "Rice Cakes (2)",       "type": "snack",    "cal": 70,  "p": 1,  "c": 15, "f": 0},
    ],
]

def seed():
    with app.app_context():
        user = User.query.filter_by(username=USERNAME).first()
        if not user:
            print(f"ERROR: No user with username '{USERNAME}' found.")
            print("Make sure you've registered an account first, then re-run this script.")
            return

        today = date.today()

        # ── Clear existing demo data for this user ──────────────────────────
        print(f"Clearing existing data for '{USERNAME}'…")
        for w in user.workouts.all():
            db.session.delete(w)
        for n in user.nutrition_logs.all():
            db.session.delete(n)
        db.session.commit()

        # ── Seed workouts (past 30 days, ~4-5 per week) ─────────────────────
        print("Seeding workouts…")
        workout_days = set()
        for days_back in range(1, 31):
            # ~65% chance of a workout on any given day
            if random.random() < 0.65:
                workout_days.add(days_back)

        # Make sure we don't have more than 2 consecutive rest days
        workout_days.update([1, 3, 5, 7, 9, 11, 13, 15, 17, 19, 22, 25, 28])

        for days_back in sorted(workout_days):
            w_date = today - timedelta(days=days_back)
            template = random.choice(WORKOUT_TEMPLATES)
            # Slightly vary duration
            duration = template["duration"] + random.randint(-5, 10)

            workout = Workout(
                user_id=user.id,
                name=template["name"],
                workout_date=w_date,
                duration_minutes=duration,
                source="manual",
            )
            db.session.add(workout)
            db.session.flush()

            for ex_data in template["exercises"]:
                # Slightly vary weight over time (simulate progression)
                weight = ex_data["kg"]
                if weight:
                    weight = round(weight * random.uniform(0.95, 1.05) * 2) / 2

                db.session.add(ExerciseLog(
                    workout_id=workout.id,
                    exercise_name=ex_data["name"],
                    sets=ex_data["sets"],
                    reps=ex_data["reps"],
                    weight_kg=weight,
                ))

        db.session.commit()
        workout_count = user.workouts.count()
        print(f"  ✓ {workout_count} workouts created")

        # ── Seed nutrition logs (past 14 days) ───────────────────────────────
        print("Seeding nutrition logs…")
        log_count = 0
        for days_back in range(0, 14):
            n_date = today - timedelta(days=days_back)

            # Pick a breakfast, lunch, dinner, snack combo
            breakfast = random.choice(NUTRITION_TEMPLATES[:3])
            lunch     = random.choice(NUTRITION_TEMPLATES[3:5])
            dinner    = random.choice(NUTRITION_TEMPLATES[5:7])
            snack     = random.choice(NUTRITION_TEMPLATES[7:])

            for items in [breakfast, lunch, dinner, snack]:
                for item in items:
                    db.session.add(NutritionLog(
                        user_id=user.id,
                        log_date=n_date,
                        food_name=item["name"],
                        calories=item["cal"],
                        protein_g=item["p"],
                        carbs_g=item["c"],
                        fat_g=item["f"],
                        meal_type=item["type"],
                    ))
                    log_count += 1

        db.session.commit()
        print(f"  ✓ {log_count} nutrition entries created")

        print(f"\n✅ Done! Log in as '{USERNAME}' and refresh your dashboard.")
        print("   Your charts and stats will now show real data.")

if __name__ == "__main__":
    seed()
