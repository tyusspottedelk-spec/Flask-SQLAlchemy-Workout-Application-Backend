from datetime import date

from server.app import app
from server.models import Exercise, Workout, WorkoutExercise, db


with app.app_context():
    db.session.execute(db.delete(WorkoutExercise))
    db.session.execute(db.delete(Workout))
    db.session.execute(db.delete(Exercise))

    squat = Exercise(
        name="Squat",
        category="Strength",
        equipment_needed=False,
    )
    row = Exercise(
        name="Dumbbell row",
        category="Strength",
        equipment_needed=True,
    )
    workout = Workout(
        date=date.today(),
        duration_minutes=45,
        notes="Example full-body workout",
    )
    workout.workout_exercises.extend(
        [
            WorkoutExercise(exercise=squat, reps=10, sets=3),
            WorkoutExercise(
                exercise=row,
                reps=12,
                sets=3,
                duration_seconds=None,
            ),
        ]
    )
    db.session.add(workout)
    db.session.commit()
