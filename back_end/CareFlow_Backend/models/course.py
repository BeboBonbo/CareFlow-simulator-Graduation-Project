from app import db
from models.associations import student_course

class Course(db.Model):
    __tablename__ = 'courses'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=True)

    lessons = db.relationship('Lesson', backref='course', lazy=True, cascade="all, delete-orphan")
    students = db.relationship('Student', secondary=student_course, back_populates='courses')

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description
        }
