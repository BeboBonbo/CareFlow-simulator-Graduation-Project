from app import db

# Association table for Student <-> Course (Many to Many) with progress
student_course = db.Table('student_course',
    db.Column('student_id', db.Integer, db.ForeignKey('students.id'), primary_key=True),
    db.Column('course_id', db.Integer, db.ForeignKey('courses.id'), primary_key=True),
    db.Column('progress', db.Integer, default=0) # e.g. percentage or completed lessons count
)

# Association table for Cohort <-> Student (Many to Many)
cohort_student = db.Table('cohort_student',
    db.Column('cohort_id', db.Integer, db.ForeignKey('cohorts.id'), primary_key=True),
    db.Column('student_id', db.Integer, db.ForeignKey('students.id'), primary_key=True)
)
