from datetime import date

from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import CheckConstraint, UniqueConstraint
from sqlalchemy.ext.associationproxy import association_proxy
from sqlalchemy.orm import validates


db = SQLAlchemy()


def _validate_text(value, field, max_length):
    if not isinstance(value, str):
        raise ValueError(f"{field} must be a string.")
    value = value.strip()
    if not value or len(value) > max_length:
        raise ValueError(f"{field} must contain 1 to {max_length} characters.")
    return value


def _validate_positive_integer(value, field, allow_none=False):
    if allow_none and value is None:
        return value
    if type(value) is not int or value <= 0:
        raise ValueError(f"{field} must be a positive integer.")
    return value


class Exercise(db.Model):
    __tablename__ = "exercises"
    __table_args__ = (
        CheckConstraint(
            "length(trim(name)) BETWEEN 1 AND 100",
            name="ck_exercises_name_length",
        ),
        CheckConstraint(
            "length(trim(category)) BETWEEN 1 AND 50",
            name="ck_exercises_category_length",
        ),
        UniqueConstraint("name", name="uq_exercises_name"),
    )

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    category = db.Column(db.String(50), nullable=False)
    equipment_needed = db.Column(db.Boolean, nullable=False, default=False)
    workout_exercises = db.relationship(
        "WorkoutExercise",
        back_populates="exercise",
        cascade="all, delete",
    )
    workouts = association_proxy(
        "workout_exercises",
        "workout",
        creator=lambda workout: WorkoutExercise(workout=workout),
    )

    @validates("name")
    def validate_name(self, _key, value):
        return _validate_text(value, "Name", 100)

    @validates("category")
    def validate_category(self, _key, value):
        return _validate_text(value, "Category", 50)

    @validates("equipment_needed")
    def validate_equipment_needed(self, _key, value):
        if not isinstance(value, bool):
            raise ValueError("Equipment needed must be a boolean.")
        return value


class Workout(db.Model):
    __tablename__ = "workouts"
    __table_args__ = (
        CheckConstraint("duration_minutes > 0", name="ck_workouts_duration_positive"),
    )

    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.Date, nullable=False)
    duration_minutes = db.Column(db.Integer, nullable=False)
    notes = db.Column(db.Text, nullable=True)
    workout_exercises = db.relationship(
        "WorkoutExercise",
        back_populates="workout",
        cascade="all, delete-orphan",
    )
    exercises = association_proxy(
        "workout_exercises",
        "exercise",
        creator=lambda exercise: WorkoutExercise(exercise=exercise),
    )

    @validates("date")
    def validate_date(self, _key, value):
        if type(value) is not date:
            raise ValueError("Date must be a date.")
        return value

    @validates("duration_minutes")
    def validate_duration_minutes(self, _key, value):
        return _validate_positive_integer(value, "Duration minutes")


class WorkoutExercise(db.Model):
    __tablename__ = "workout_exercises"
    __table_args__ = (
        CheckConstraint(
            "(reps IS NULL AND sets IS NULL) OR (reps > 0 AND sets > 0)",
            name="ck_workout_exercises_reps_sets_positive",
        ),
        CheckConstraint(
            "duration_seconds IS NULL OR duration_seconds > 0",
            name="ck_workout_exercises_duration_positive",
        ),
        UniqueConstraint(
            "workout_id",
            "exercise_id",
            name="uq_workout_exercises_pair",
        ),
    )

    id = db.Column(db.Integer, primary_key=True)
    workout_id = db.Column(
        db.Integer,
        db.ForeignKey("workouts.id", ondelete="CASCADE"),
        nullable=False,
    )
    exercise_id = db.Column(
        db.Integer,
        db.ForeignKey("exercises.id", ondelete="CASCADE"),
        nullable=False,
    )
    reps = db.Column(db.Integer, nullable=True)
    sets = db.Column(db.Integer, nullable=True)
    duration_seconds = db.Column(db.Integer, nullable=True)
    workout = db.relationship("Workout", back_populates="workout_exercises")
    exercise = db.relationship("Exercise", back_populates="workout_exercises")

    @validates("reps", "sets", "duration_seconds")
    def validate_positive_values(self, key, value):
        return _validate_positive_integer(value, key.replace("_", " "), allow_none=True)


WorkoutExercises = WorkoutExercise
