from sqlalchemy.orm import Session
from sqlalchemy import and_
from datetime import datetime
from app.models.class_model import Class, ProcessStatus
from app.schemas.class_schema import ClassCreateSchema, ClassUpdateSchema


class ClassService:

    @staticmethod
    def create_class(db: Session, teacher_id: int, data: ClassCreateSchema) -> Class:
        """Create a new class for a teacher."""
        new_class = Class(
            teacher_id=teacher_id,
            name=data.name,
            subject=data.subject,
            tuition_fee=data.tuition_fee,
            sessions_per_week=data.sessions_per_week,
            start_time=data.start_time,
            schedule=data.schedule,
            process=ProcessStatus.PENDING
        )
        db.add(new_class)
        db.commit()
        db.refresh(new_class)
        return new_class

    @staticmethod
    def get_class_by_id(db: Session, class_id: int, teacher_id: int) -> Class:
        """Get a class by ID, ensuring it belongs to the teacher."""
        return db.query(Class).filter(
            and_(
                Class.id == class_id,
                Class.teacher_id == teacher_id
            )
        ).first()

    @staticmethod
    def get_all_classes_by_teacher(db: Session, teacher_id: int) -> list:
        """Get all classes for a teacher."""
        return db.query(Class).filter(Class.teacher_id == teacher_id).all()

    @staticmethod
    def update_class(db: Session, class_id: int, teacher_id: int, data: ClassUpdateSchema) -> Class:
        """Update a class, ensuring it belongs to the teacher."""
        db_class = db.query(Class).filter(
            and_(
                Class.id == class_id,
                Class.teacher_id == teacher_id
            )
        ).first()

        if not db_class:
            return None

        update_dict = data.model_dump(exclude_unset=True)
        for key, value in update_dict.items():
            setattr(db_class, key, value)

        db_class.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(db_class)
        return db_class

    @staticmethod
    def delete_class(db: Session, class_id: int, teacher_id: int) -> bool:
        """Delete a class, ensuring it belongs to the teacher."""
        db_class = db.query(Class).filter(
            and_(
                Class.id == class_id,
                Class.teacher_id == teacher_id
            )
        ).first()

        if not db_class:
            return False

        db.delete(db_class)
        db.commit()
        return True
