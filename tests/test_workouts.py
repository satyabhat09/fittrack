"""Tests for the workouts JSON API: creation, listing, ownership isolation."""
import json


def test_create_workout_requires_login(client):
    resp = client.post("/api/v1/workouts", json={"name": "Leg Day", "workout_date": "2026-06-01"})
    assert resp.status_code in (302, 401)


def test_create_workout_success(auth_client):
    resp = auth_client.post(
        "/api/v1/workouts",
        json={
            "name": "Leg Day",
            "workout_date": "2026-06-01",
            "duration_minutes": 60,
            "exercises": [
                {"exercise_name": "Squat", "sets": 4, "reps": 8, "weight_kg": 80}
            ],
        },
    )
    assert resp.status_code == 201
    data = resp.get_json()
    assert data["name"] == "Leg Day"
    assert len(data["exercises"]) == 1
    assert data["exercises"][0]["exercise_name"] == "Squat"


def test_create_workout_missing_fields_returns_400(auth_client):
    resp = auth_client.post("/api/v1/workouts", json={"name": "Missing date"})
    assert resp.status_code == 400


def test_create_workout_invalid_date_format_returns_400(auth_client):
    resp = auth_client.post(
        "/api/v1/workouts", json={"name": "Bad date", "workout_date": "06/01/2026"}
    )
    assert resp.status_code == 400


def test_list_workouts_only_returns_own_workouts(client, app):
    from app.extensions import db
    from app.models.user import User
    from app.models.workout import Workout
    from datetime import date

    with app.app_context():
        user_a = User(username="alice", email="alice@example.com")
        user_a.set_password("password123")
        user_b = User(username="bob", email="bob@example.com")
        user_b.set_password("password123")
        db.session.add_all([user_a, user_b])
        db.session.commit()

        db.session.add(Workout(user_id=user_a.id, name="Alice's Run", workout_date=date.today()))
        db.session.add(Workout(user_id=user_b.id, name="Bob's Lift", workout_date=date.today()))
        db.session.commit()

    client.post("/auth/login", data={"email": "alice@example.com", "password": "password123"})
    resp = client.get("/api/v1/workouts")
    data = resp.get_json()

    names = [w["name"] for w in data["items"]]
    assert "Alice's Run" in names
    assert "Bob's Lift" not in names


def test_delete_workout_not_owned_returns_404(client, app):
    from app.extensions import db
    from app.models.user import User
    from app.models.workout import Workout
    from datetime import date

    with app.app_context():
        owner = User(username="owner", email="owner@example.com")
        owner.set_password("password123")
        intruder = User(username="intruder", email="intruder@example.com")
        intruder.set_password("password123")
        db.session.add_all([owner, intruder])
        db.session.commit()

        w = Workout(user_id=owner.id, name="Private Workout", workout_date=date.today())
        db.session.add(w)
        db.session.commit()
        workout_id = w.id

    client.post("/auth/login", data={"email": "intruder@example.com", "password": "password123"})
    resp = client.delete(f"/api/v1/workouts/{workout_id}")
    assert resp.status_code == 404
