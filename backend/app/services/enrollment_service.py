from sqlalchemy.orm import Session
from app.models.enrollment_model import Enrollment
from app.models.class_model import Class
from app.models.student_model import Student


class EnrollmentService:
    @staticmethod
    def add_student_to_class(db: Session, class_id: int, student_id: int):
        # ensure class exists
        cls = db.query(Class).filter(Class.id == class_id).first()
        if not cls:
            return None, "Class not found"

        student = db.query(Student).filter(Student.user_id == student_id).first()
        # Student model may store user relationship; try both id fields
        if not student:
            # try id lookup if Student.id equals given
            student = db.query(Student).filter(Student.id == student_id).first()
        if not student:
            return None, "Student not found"

        # Prevent duplicate
        existing = db.query(Enrollment).filter(
            Enrollment.class_id == class_id,
            Enrollment.student_id == student.id,
        ).first()
        if existing:
            return existing, None

        enrollment = Enrollment(class_id=class_id, student_id=student.id)
        db.add(enrollment)
        db.commit()
        db.refresh(enrollment)
        return enrollment, None

    @staticmethod
    def remove_student_from_class(db: Session, class_id: int, student_id: int) -> bool:
        enroll = db.query(Enrollment).filter(
            Enrollment.class_id == class_id,
            Enrollment.student_id == student_id,
        ).first()
        if not enroll:
            return False
        db.delete(enroll)
        db.commit()
        return True
