from marshmallow import Schema, fields

class CourseSchema(Schema):
    id = fields.Int(dump_only=True)
    title = fields.Str(required=True)
    description = fields.Str()

class LessonSchema(Schema):
    id = fields.Int(dump_only=True)
    title = fields.Str(required=True)
    content = fields.Str()
    course_id = fields.Int(required=True)

class QuizSchema(Schema):
    id = fields.Int(dump_only=True)
    title = fields.Str(required=True)
    lesson_id = fields.Int(required=True)

class StudentSchema(Schema):
    id = fields.Int(dump_only=True)
    name = fields.Str(required=True)
    email = fields.Email(required=True)

class CohortSchema(Schema):
    id = fields.Int(dump_only=True)
    name = fields.Str(required=True)
    start_date = fields.Date(allow_none=True)
    end_date = fields.Date(allow_none=True)
