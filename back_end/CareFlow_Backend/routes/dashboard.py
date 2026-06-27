from flask import Blueprint, jsonify
from app import db
from models import Course, Student
from models.associations import student_course

dashboard_bp = Blueprint('dashboard', __name__)

@dashboard_bp.route('/courses', methods=['GET'])
def list_courses():
    """
    List all courses for instructor
    ---
    responses:
      200:
        description: A list of courses
    """
    courses = Course.query.all()
    data = [{"id": c.id, "title": c.title, "students_count": len(c.students)} for c in courses]
    return jsonify({"success": True, "data": data})

@dashboard_bp.route('/courses/<int:id>/students', methods=['GET'])
def get_students_count(id):
    """
    Get number of students per course
    ---
    parameters:
      - in: path
        name: id
        required: true
        type: integer
    responses:
      200:
        description: Number of students
    """
    course = Course.query.get_or_404(id)
    return jsonify({"success": True, "data": {"course_id": id, "students_count": len(course.students)}})

@dashboard_bp.route('/courses/<int:id>/progress', methods=['GET'])
def get_course_progress(id):
    """
    Track student progress per course
    ---
    parameters:
      - in: path
        name: id
        required: true
        type: integer
    responses:
      200:
        description: Progress of students in the course
    """
    # Query association table for this course
    results = db.session.query(Student.name, student_course.c.progress)\
        .join(student_course, Student.id == student_course.c.student_id)\
        .filter(student_course.c.course_id == id).all()
    
    data = [{"student_name": r[0], "progress": r[1]} for r in results]
    return jsonify({"success": True, "data": data})
