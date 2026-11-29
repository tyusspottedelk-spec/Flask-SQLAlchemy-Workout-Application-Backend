# Workout API

A Flask API for managing exercises, workouts, and the exercise prescriptions
attached to each workout.

## Setup

Install dependencies with Pipenv:

```bash
pipenv install --dev
```

Apply the database migrations:

```bash
pipenv run flask --app server.app db upgrade
```

Load the example data (rerunning the seed resets workout data):

```bash
pipenv run python -m server.seed
```

Run the API on port 5555:

```bash
pipenv run flask --app server.app run --port 5555
```

## Endpoints

| Method | Path | Purpose |
| --- | --- | --- |
| GET | `/workouts` | List workouts |
| GET | `/workouts/<workout_id>` | View a workout and its exercise prescriptions |
| POST | `/workouts` | Create a workout |
| DELETE | `/workouts/<workout_id>` | Delete a workout and its prescriptions |
| GET | `/exercises` | List exercises |
| GET | `/exercises/<exercise_id>` | View an exercise |
| POST | `/exercises` | Create an exercise |
| DELETE | `/exercises/<exercise_id>` | Delete an exercise and its prescriptions |
| POST | `/workouts/<workout_id>/exercises/<exercise_id>/workout_exercises` | Add an exercise to a workout |

Workout creation accepts `date` (`YYYY-MM-DD`), `duration_minutes`, and optional
`notes`. Exercise creation accepts `name`, `category`, and `equipment_needed`.
The add-exercise endpoint accepts optional `reps`, `sets`, and
`duration_seconds`; `reps` and `sets` must be supplied together.
The API intentionally has no update operations or endpoint to remove an
exercise from a workout.

Example requests:

```bash
curl -X POST http://localhost:5555/workouts \
  -H 'Content-Type: application/json' \
  -d '{"date":"2026-03-04","duration_minutes":45,"notes":"Strength session"}'

curl -X POST http://localhost:5555/exercises \
  -H 'Content-Type: application/json' \
  -d '{"name":"Squat","category":"Strength","equipment_needed":false}'

curl -X POST http://localhost:5555/workouts/1/exercises/1/workout_exercises \
  -H 'Content-Type: application/json' \
  -d '{"reps":10,"sets":3}'
```

Run tests with:

```bash
pipenv run pytest
```
