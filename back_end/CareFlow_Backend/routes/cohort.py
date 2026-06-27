from flask import Blueprint, request, jsonify
from app import db
from models import Cohort, Student, Course
from models.associations import student_course
from schemas import CohortSchema, StudentSchema
from datetime import datetime

cohort_bp = Blueprint('cohort', __name__)
cohort_schema = CohortSchema()
cohorts_schema = CohortSchema(many=True)
student_schema = StudentSchema()

@cohort_bp.route('/', methods=['GET'])
def get_cohorts():
    """
    List all cohorts
    ---
    responses:
      200:
        description: A list of cohorts
    """
    cohorts = Cohort.query.all()
    return jsonify({"success": True, "data": cohorts_schema.dump(cohorts)})

@cohort_bp.route('/', methods=['POST'])
def create_cohort():
    """
    Create a new cohort
    ---
    parameters:
      - in: body
        name: body
        required: true
        schema:
          type: object
          properties:
            name:
              type: string
            start_date:
              type: string
              format: date
            end_date:
              type: string
              format: date
    responses:
      201:
        description: Created cohort
    """
    data = request.get_json()
    errors = cohort_schema.validate(data)
    if errors:
        return jsonify({"success": False, "message": str(errors)}), 400
    
    # Parse dates if provided
    start_date = datetime.strptime(data['start_date'], '%Y-%m-%d').date() if data.get('start_date') else None
    end_date = datetime.strptime(data['end_date'], '%Y-%m-%d').date() if data.get('end_date') else None
    
    cohort = Cohort(name=data['name'], start_date=start_date, end_date=end_date)
    db.session.add(cohort)
    db.session.commit()
    return jsonify({"success": True, "data": cohort_schema.dump(cohort), "message": "Cohort created"}), 201

@cohort_bp.route('/<int:id>/students', methods=['POST'])
def assign_student_to_cohort(id):
    """
    Assign a student to a cohort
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
            student_id:
              type: integer
    responses:
      200:
        description: Student assigned to cohort
    """
    cohort = Cohort.query.get_or_404(id)
    data = request.get_json()
    student = Student.query.get_or_404(data['student_id'])
    
    if student not in cohort.students:
        cohort.students.append(student)
        db.session.commit()
    
    return jsonify({"success": True, "message": f"Student {student.name} assigned to cohort {cohort.name}"})

@cohort_bp.route('/students/assign_course', methods=['POST'])
def assign_student_to_course():
    """
    Assign a student to a course
    ---
    parameters:
      - in: body
        name: body
        required: true
        schema:
          type: object
          properties:
            student_id:
              type: integer
            course_id:
              type: integer
    responses:
      200:
        description: Student assigned to course
    """
    data = request.get_json()
    student = Student.query.get_or_404(data['student_id'])
    course = Course.query.get_or_404(data['course_id'])
    
    if course not in student.courses:
        student.courses.append(course)
        db.session.commit()
    
    return jsonify({"success": True, "message": f"Student {student.name} assigned to course {course.title}"})
