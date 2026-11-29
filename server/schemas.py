from marshmallow import Schema, fields, validate, validates_schema, ValidationError


def non_blank(value):
    if not value.strip():
        raise ValidationError("Field must not be blank.")


class ExerciseSchema(Schema):
    id = fields.Integer(dump_only=True)
    name = fields.String(required=True, validate=[validate.Length(min=1, max=100), non_blank])
    category = fields.String(required=True, validate=[validate.Length(min=1, max=50), non_blank])
    equipment_needed = fields.Boolean(required=True)


class WorkoutExerciseSchema(Schema):
    id = fields.Integer(dump_only=True)
    reps = fields.Integer(
        allow_none=True,
        load_default=None,
        validate=validate.Range(min=1),
    )
    sets = fields.Integer(
        allow_none=True,
        load_default=None,
        validate=validate.Range(min=1),
    )
    duration_seconds = fields.Integer(
        allow_none=True,
        load_default=None,
        validate=validate.Range(min=1),
    )
    exercise = fields.Nested(ExerciseSchema, dump_only=True)

    @validates_schema
    def validate_reps_and_sets(self, data, **kwargs):
        if (data["reps"] is None) != (data["sets"] is None):
            raise ValidationError("Reps and sets must be provided together.")


class WorkoutSchema(Schema):
    id = fields.Integer(dump_only=True)
    date = fields.Date(required=True)
    duration_minutes = fields.Integer(required=True, validate=validate.Range(min=1))
    notes = fields.String(allow_none=True, load_default=None)
    workout_exercises = fields.Nested(WorkoutExerciseSchema, many=True, dump_only=True)


class WorkoutExerciseCreateSchema(WorkoutExerciseSchema):
    id = fields.Integer(dump_only=True)
    exercise = fields.Nested(ExerciseSchema, dump_only=True)
