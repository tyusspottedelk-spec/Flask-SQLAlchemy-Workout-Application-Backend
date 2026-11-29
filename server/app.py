from flask import Flask, jsonify, request
from flask_migrate import Migrate
from marshmallow import ValidationError
from sqlalchemy.exc import IntegrityError
from werkzeug.exceptions import BadRequest

from server.models import Exercise, Workout, WorkoutExercise, db
from server.schemas import (
    ExerciseSchema,
    WorkoutExerciseCreateSchema,
    WorkoutExerciseSchema,
    WorkoutSchema,
)

migrate = Migrate()


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_mapping(
        SQLALCHEMY_DATABASE_URI="sqlite:///app.db",
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
    )
    if test_config:
        app.config.update(test_config)

    db.init_app(app)
    migrate.init_app(app, db)

    workout_schema = WorkoutSchema()
    workouts_schema = WorkoutSchema(many=True)
    exercise_schema = ExerciseSchema()
    exercises_schema = ExerciseSchema(many=True)
    workout_exercise_schema = WorkoutExerciseSchema()
    workout_exercise_create_schema = WorkoutExerciseCreateSchema()

    @app.errorhandler(ValidationError)
    def handle_validation_error(error):
        return jsonify({"errors": error.messages}), 400

    @app.errorhandler(BadRequest)
    def handle_bad_request(_error):
        return jsonify({"error": "Invalid JSON request."}), 400

    @app.get("/workouts")
    def list_workouts():
        workouts = db.session.execute(
            db.select(Workout).order_by(Workout.id)
        ).scalars()
        return jsonify(workouts_schema.dump(workouts))

    @app.post("/workouts")
    def create_workout():
        workout = Workout(**workout_schema.load(request.get_json()))
        db.session.add(workout)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            return jsonify({"error": "Workout violates a database constraint."}), 409
        return jsonify(workout_schema.dump(workout)), 201

    @app.get("/workouts/<int:workout_id>")
    def get_workout(workout_id):
        workout = db.session.get(Workout, workout_id)
        if workout is None:
            return jsonify({"error": "Workout not found."}), 404
        return jsonify(workout_schema.dump(workout))

    @app.delete("/workouts/<int:workout_id>")
    def delete_workout(workout_id):
        workout = db.session.get(Workout, workout_id)
        if workout is None:
            return jsonify({"error": "Workout not found."}), 404
        db.session.delete(workout)
        db.session.commit()
        return "", 204

    @app.post(
        "/workouts/<int:workout_id>/exercises/<int:exercise_id>/workout_exercises"
    )
    def add_exercise_to_workout(workout_id, exercise_id):
        request_data = request.get_json() if request.data else {}
        payload = workout_exercise_create_schema.load(request_data)
        workout = db.session.get(Workout, workout_id)
        if workout is None:
            return jsonify({"error": "Workout not found."}), 404
        exercise = db.session.get(Exercise, exercise_id)
        if exercise is None:
            return jsonify({"error": "Exercise not found."}), 404

        association = WorkoutExercise(
            workout=workout,
            exercise=exercise,
            **payload,
        )
        db.session.add(association)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            return jsonify(
                {"error": "Exercise is already in this workout or violates a constraint."}
            ), 409
        return jsonify(workout_exercise_schema.dump(association)), 201

    @app.get("/exercises")
    def list_exercises():
        exercises = db.session.execute(
            db.select(Exercise).order_by(Exercise.id)
        ).scalars()
        return jsonify(exercises_schema.dump(exercises))

    @app.post("/exercises")
    def create_exercise():
        exercise = Exercise(**exercise_schema.load(request.get_json()))
        db.session.add(exercise)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            return jsonify({"error": "Exercise violates a database constraint."}), 409
        return jsonify(exercise_schema.dump(exercise)), 201

    @app.get("/exercises/<int:exercise_id>")
    def get_exercise(exercise_id):
        exercise = db.session.get(Exercise, exercise_id)
        if exercise is None:
            return jsonify({"error": "Exercise not found."}), 404
        return jsonify(exercise_schema.dump(exercise))

    @app.delete("/exercises/<int:exercise_id>")
    def delete_exercise(exercise_id):
        exercise = db.session.get(Exercise, exercise_id)
        if exercise is None:
            return jsonify({"error": "Exercise not found."}), 404
        db.session.delete(exercise)
        db.session.commit()
        return "", 204

    return app


app = create_app()


if __name__ == "__main__":
    app.run(port=5555, debug=True)
