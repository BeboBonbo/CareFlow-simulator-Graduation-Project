from app import create_app, db
from models import Course, Lesson, Quiz, Student, Cohort
from datetime import date

def seed_data():
    app = create_app()
    with app.app_context():
        # Create tables
        db.create_all()

        # Check if data already exists
        if Course.query.first():
            print("Database already seeded.")
            return

        print("Seeding database...")

        # 1. Create Courses
        python_basics = Course(title="Python Basics", description="Introduction to Python programming.")
        flask_web = Course(title="Flask Web Development", description="Building web APIs with Flask.")
        db.session.add_all([python_basics, flask_web])
        db.session.commit()

        # 2. Create Lessons
        l1 = Lesson(title="Variables and Data Types", content="Learn about ints, strings, etc.", course_id=python_basics.id)
        l2 = Lesson(title="Loops and Conditionals", content="Learn about for, while, if.", course_id=python_basics.id)
        l3 = Lesson(title="Introduction to Flask", content="Setting up your first app.", course_id=flask_web.id)
        db.session.add_all([l1, l2, l3])
        db.session.commit()

        # 3. Create Quizzes
        q1 = Quiz(title="Basic Syntax Quiz", lesson_id=l1.id)
        q2 = Quiz(title="Loop Logic Quiz", lesson_id=l2.id)
        db.session.add_all([q1, q2])

        # 4. Create Students
        alice = Student(name="Alice Smith", email="alice@example.com")
        bob = Student(name="Bob Johnson", email="bob@example.com")
        db.session.add_all([alice, bob])
        db.session.commit()

        # 5. Create Cohort
        spring_2024 = Cohort(name="Spring 2024", start_date=date(2024, 3, 1), end_date=date(2024, 6, 30))
        db.session.add(spring_2024)
        db.session.commit()

        # 6. Assign Students to Cohort and Courses
        spring_2024.students.append(alice)
        spring_2024.students.append(bob)
        
        alice.courses.append(python_basics)
        bob.courses.append(python_basics)
        bob.courses.append(flask_web)

        db.session.commit()
        print("Database seeded successfully!")

if __name__ == "__main__":
    seed_data()
