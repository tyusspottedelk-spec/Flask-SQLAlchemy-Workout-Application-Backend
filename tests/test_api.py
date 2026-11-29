from datetime import date

import pytest
from sqlalchemy.exc import IntegrityError

from server.app import create_app
from server.models import Exercise, Workout, WorkoutExercise, db


@pytest.fixture
def app():
    app = create_app(
        {
            "TESTING": True,
            "SQLALCHEMY_DATABASE_URI": "sqlite://",
        }
    )
    with app.app_context():
        db.create_all()
    yield app
    with app.app_context():
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


def test_workout_and_exercise_lifecycle(client, app):
    workout_response = client.post(
        "/workouts",
        json={
            "date": "2026-03-04",
            "duration_minutes": 45,
            "notes": "Strength session",
        },
    )
    exercise_response = client.post(
        "/exercises",
        json={
            "name": "Squat",
            "category": "Strength",
            "equipment_needed": False,
        },
    )

    assert workout_response.status_code == 201
    assert exercise_response.status_code == 201
    workout_id = workout_response.json["id"]
    exercise_id = exercise_response.json["id"]
    path = (
        f"/workouts/{workout_id}/exercises/{exercise_id}/workout_exercises"
    )

    add_response = client.post(path, json={"reps": 10, "sets": 3})
    assert add_response.status_code == 201
    assert add_response.json["reps"] == 10
    assert add_response.json["exercise"]["name"] == "Squat"

    workout_response = client.get(f"/workouts/{workout_id}")
    assert workout_response.status_code == 200
    assert workout_response.json["workout_exercises"][0]["sets"] == 3
    assert workout_response.json["date"] == "2026-03-04"
    assert client.get(f"/exercises/{exercise_id}").json["category"] == "Strength"
    assert client.get("/workouts").status_code == 200
    assert client.get("/exercises").status_code == 200

    assert client.post(path, json={}).status_code == 409
    assert client.delete(f"/workouts/{workout_id}").status_code == 204
    with app.app_context():
        assert db.session.get(WorkoutExercise, 1) is None
    assert client.delete(f"/exercises/{exercise_id}").status_code == 204
    assert client.get(f"/workouts/{workout_id}").status_code == 404


@pytest.mark.parametrize(
    "path,payload",
    [
        ("/workouts", {"date": "not-a-date", "duration_minutes": 20}),
        ("/workouts", {"date": "2026-01-01", "duration_minutes": 0}),
        (
            "/exercises",
            {"name": "   ", "category": "Strength", "equipment_needed": False},
        ),
        (
            "/exercises",
            {"name": "Push-up", "category": "", "equipment_needed": False},
        ),
        (
            "/exercises",
            {"name": "Push-up", "category": "Strength"},
        ),
    ],
)
def test_schema_rejects_invalid_payloads(client, path, payload):
    assert client.post(path, json=payload).status_code == 400


def test_schema_requires_reps_and_sets_together(client):
    workout = client.post(
        "/workouts",
        json={"date": "2026-01-01", "duration_minutes": 20},
    ).json
    exercise = client.post(
        "/exercises",
        json={
            "name": "Plank",
            "category": "Core",
            "equipment_needed": False,
        },
    ).json

    response = client.post(
        f"/workouts/{workout['id']}/exercises/{exercise['id']}/workout_exercises",
        json={"reps": 10},
    )
    assert response.status_code == 400


def test_deleting_exercise_removes_its_workout_exercises(client, app):
    workout = client.post(
        "/workouts",
        json={"date": "2026-01-01", "duration_minutes": 20},
    ).json
    exercise = client.post(
        "/exercises",
        json={
            "name": "Deadlift",
            "category": "Strength",
            "equipment_needed": True,
        },
    ).json
    client.post(
        f"/workouts/{workout['id']}/exercises/{exercise['id']}/workout_exercises",
        json={"duration_seconds": 30},
    )

    assert client.delete(f"/exercises/{exercise['id']}").status_code == 204
    with app.app_context():
        assert db.session.query(WorkoutExercise).count() == 0
        assert db.session.get(Workout, workout["id"]) is not None


def test_model_validations_reject_invalid_values(app):
    with app.app_context():
        with pytest.raises(ValueError):
            Exercise(name=" ", category="Strength")
        with pytest.raises(ValueError):
            Workout(date=date.today(), duration_minutes=0)
        with pytest.raises(ValueError):
            WorkoutExercise(reps=0)


def test_database_constraints_reject_invalid_and_duplicate_rows(app):
    with app.app_context():
        with pytest.raises(IntegrityError):
            db.session.execute(
                db.insert(Workout.__table__).values(
                    date=date(2026, 1, 1),
                    duration_minutes=0,
                )
            )
            db.session.commit()
        db.session.rollback()

        exercise = Exercise(
            name="Push-up",
            category="Strength",
            equipment_needed=False,
        )
        workout = Workout(date=date(2026, 1, 1), duration_minutes=30)
        db.session.add_all([exercise, workout])
        db.session.commit()

        association = WorkoutExercise(
            workout_id=workout.id,
            exercise_id=exercise.id,
            reps=10,
            sets=3,
        )
        db.session.add(association)
        db.session.commit()

        with pytest.raises(IntegrityError):
            db.session.add(
                WorkoutExercise(
                    workout_id=workout.id,
                    exercise_id=exercise.id,
                    reps=8,
                    sets=3,
                )
            )
            db.session.commit()
        db.session.rollback()
