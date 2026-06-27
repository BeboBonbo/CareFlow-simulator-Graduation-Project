from app import db
from models.associations import student_course, cohort_student

class Student(db.Model):
    __tablename__ = 'students'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)

    courses = db.relationship('Course', secondary=student_course, back_populates='students')
    cohorts = db.relationship('Cohort', secondary=cohort_student, back_populates='students')

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "email": self.email
        }
