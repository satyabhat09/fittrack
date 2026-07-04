"""Profile routes — view and update user profile."""
from flask import render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from app.blueprints.profile import profile_bp
from app.extensions import db


@profile_bp.route("/")
@login_required
def index():
    return render_template("profile/index.html")


@profile_bp.route("/update", methods=["POST"])
@login_required
def update():
    u = current_user
    u.display_name        = request.form.get("display_name", "").strip() or None
    u.bio                 = request.form.get("bio", "").strip() or None
    u.age                 = int(request.form.get("age") or 0) or None
    u.height_cm           = float(request.form.get("height_cm") or 0) or None
    u.weight_kg           = float(request.form.get("weight_kg") or 0) or None
    u.fitness_goal        = request.form.get("fitness_goal") or None
    u.daily_calorie_goal  = int(request.form.get("daily_calorie_goal") or 2000)
    u.weekly_workout_goal = int(request.form.get("weekly_workout_goal") or 4)
    db.session.commit()
    flash("Profile updated!", "success")
    return redirect(url_for("profile.index"))


@profile_bp.route("/theme", methods=["POST"])
@login_required
def toggle_theme():
    current_user.dark_mode = not current_user.dark_mode
    db.session.commit()
    return jsonify(dark_mode=current_user.dark_mode)
