from flask import Blueprint, request, jsonify
from app import db
from models import Course, Lesson, Quiz
from schemas import CourseSchema, LessonSchema, QuizSchema

curriculum_bp = Blueprint('curriculum', __name__)

course_schema = CourseSchema()
courses_schema = CourseSchema(many=True)
lesson_schema = LessonSchema()
lessons_schema = LessonSchema(many=True)
quiz_schema = QuizSchema()
quizzes_schema = QuizSchema(many=True)

@curriculum_bp.route('/courses', methods=['GET'])
def get_courses():
    """
    Get all courses
    ---
    responses:
      200:
        description: A list of courses
    """
    courses = Course.query.all()
    return jsonify({"success": True, "data": courses_schema.dump(courses)})

@curriculum_bp.route('/courses', methods=['POST'])
def create_course():
    """
    Create a new course
    ---
    parameters:
      - in: body
        name: body
        required: true
        schema:
          type: object
          properties:
            title:
              type: string
            description:
              type: string
    responses:
      201:
        description: Created course
    """
    data = request.get_json()
    errors = course_schema.validate(data)
    if errors:
        return jsonify({"success": False, "message": str(errors)}), 400
    course = Course(title=data['title'], description=data.get('description'))
    db.session.add(course)
    db.session.commit()
    return jsonify({"success": True, "data": course_schema.dump(course), "message": "Course created"}), 201

@curriculum_bp.route('/courses/<int:id>', methods=['GET'])
def get_course(id):
    """
    Get course by ID
    ---
    parameters:
      - in: path
        name: id
        required: true
        type: integer
    responses:
      200:
        description: Course details
    """
    course = Course.query.get_or_404(id)
    return jsonify({"success": True, "data": course_schema.dump(course)})

@curriculum_bp.route('/courses/<int:id>', methods=['PUT'])
def update_course(id):
    """
    Update course
    ---
    parameters:
      - in: path
        name: id
        required: true
        type: integer
      - in: body
        name: body
        required: true
        schema:
          type: object
          properties:
            title:
              type: string
            description:
              type: string
    responses:
      200:
        description: Updated course
    """
    course = Course.query.get_or_404(id)
    data = request.get_json()
    if 'title' in data:
        course.title = data['title']
    if 'description' in data:
        course.description = data['description']
    db.session.commit()
    return jsonify({"success": True, "data": course_schema.dump(course), "message": "Course updated"})

@curriculum_bp.route('/courses/<int:id>', methods=['DELETE'])
def delete_course(id):
    """
    Delete course
    ---
    parameters:
      - in: path
        name: id
        required: true
        type: integer
    responses:
      200:
        description: Deleted course
    """
    course = Course.query.get_or_404(id)
    db.session.delete(course)
    db.session.commit()
    return jsonify({"success": True, "data": {}, "message": "Course deleted"})

# LESSONS
@curriculum_bp.route('/lessons', methods=['GET'])
def get_lessons():
    """
    Get all lessons
    ---
    responses:
      200:
        description: A list of lessons
    """
    lessons = Lesson.query.all()
    return jsonify({"success": True, "data": lessons_schema.dump(lessons)})

@curriculum_bp.route('/lessons', methods=['POST'])
def create_lesson():
    """
    Create a new lesson
    ---
    parameters:
      - in: body
        name: body
        required: true
        schema:
          type: object
          properties:
            title:
              type: string
            content:
              type: string
            course_id:
              type: integer
    responses:
      201:
        description: Created lesson
    """
    data = request.get_json()
    errors = lesson_schema.validate(data)
    if errors:
        return jsonify({"success": False, "message": str(errors)}), 400
    lesson = Lesson(title=data['title'], content=data.get('content'), course_id=data['course_id'])
    db.session.add(lesson)
    db.session.commit()
    return jsonify({"success": True, "data": lesson_schema.dump(lesson), "message": "Lesson created"}), 201

@curriculum_bp.route('/lessons/<int:id>', methods=['DELETE'])
def delete_lesson(id):
    """
    Delete lesson
    ---
    parameters:
      - in: path
        name: id
        required: true
        type: integer
    responses:
      200:
        description: Deleted lesson
    """
    lesson = Lesson.query.get_or_404(id)
    db.session.delete(lesson)
    db.session.commit()
    return jsonify({"success": True, "data": {}, "message": "Lesson deleted"})

# QUIZZES
@curriculum_bp.route('/quizzes', methods=['GET'])
def get_quizzes():
    """
    Get all quizzes
    ---
    responses:
      200:
        description: A list of quizzes
    """
    quizzes = Quiz.query.all()
    return jsonify({"success": True, "data": quizzes_schema.dump(quizzes)})

@curriculum_bp.route('/quizzes', methods=['POST'])
def create_quiz():
    """
    Create a new quiz
    ---
    parameters:
      - in: body
        name: body
        required: true
        schema:
          type: object
          properties:
            title:
              type: string
            lesson_id:
              type: integer
    responses:
      201:
        description: Created quiz
    """
    data = request.get_json()
    errors = quiz_schema.validate(data)
    if errors:
        return jsonify({"success": False, "message": str(errors)}), 400
    quiz = Quiz(title=data['title'], lesson_id=data['lesson_id'])
    db.session.add(quiz)
    db.session.commit()
    return jsonify({"success": True, "data": quiz_schema.dump(quiz), "message": "Quiz created"}), 201
