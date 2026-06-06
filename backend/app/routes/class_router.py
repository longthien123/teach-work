from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import SessionLocal
from app.core.security import get_current_user
from app.models.user_model import User
from app.models.teacher_model import Teacher
from app.models.student_model import Student
from app.schemas.class_schema import ClassCreateSchema, ClassUpdateSchema, ClassResponseSchema
from app.services.class_service import ClassService
from app.schemas.enrollment_schema import EnrollSchema, EnrollResponseSchema
from app.services.enrollment_service import EnrollmentService

router = APIRouter(
    prefix="/classes",
    tags=["Classes"]
)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_teacher_id(
        current_user: User = Depends(get_current_user), 
        db: Session = Depends(get_db)
        ) -> int:
    """Get teacher_id from current user, ensuring user is a teacher."""
    if current_user.role != "teacher":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only teachers can manage classes"
        )
    
    teacher = db.query(Teacher).filter(Teacher.user_id == current_user.id).first()
    if not teacher:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Teacher profile not found"
        )
    
    return teacher.id


@router.post("/", response_model=ClassResponseSchema, status_code=status.HTTP_201_CREATED)
def create_class(
    class_data: ClassCreateSchema,
    teacher_id: int = Depends(get_teacher_id),
    db: Session = Depends(get_db)
):
    """Create a new class (teacher only)."""
    new_class = ClassService.create_class(db, teacher_id, class_data)
    return new_class


@router.post("/{class_id}/enroll", response_model=EnrollResponseSchema, status_code=status.HTTP_201_CREATED)
def enroll_student(
    class_id: int,
    payload: EnrollSchema,
    teacher_id: int = Depends(get_teacher_id),
    db: Session = Depends(get_db)
):
    """Enroll a student into the teacher's class."""
    # ensure class belongs to teacher
    db_class = ClassService.get_class_by_id(db, class_id, teacher_id)
    if not db_class:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Class not found")

    enrollment, err = EnrollmentService.add_student_to_class(db, class_id, payload.student_id)
    if err:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=err)
    return enrollment


@router.delete("/{class_id}/enroll/{student_id}", status_code=status.HTTP_204_NO_CONTENT)
def unenroll_student(
    class_id: int,
    student_id: int,
    teacher_id: int = Depends(get_teacher_id),
    db: Session = Depends(get_db)
):
    """Remove a student from the teacher's class."""
    db_class = ClassService.get_class_by_id(db, class_id, teacher_id)
    if not db_class:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Class not found")

    success = EnrollmentService.remove_student_from_class(db, class_id, student_id)
    if not success:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Enrollment not found")
    return {"message": "Student removed from class"}


@router.get("/", response_model=list[ClassResponseSchema])
def get_my_classes(
    teacher_id: int = Depends(get_teacher_id),
    db: Session = Depends(get_db)
):
    """Get all classes for the current teacher."""
    classes = ClassService.get_all_classes_by_teacher(db, teacher_id)
    return classes


@router.get("/{class_id}", response_model=ClassResponseSchema)
def get_class(
    class_id: int,
    teacher_id: int = Depends(get_teacher_id),
    db: Session = Depends(get_db)
):
    """Get a specific class by ID (teacher only)."""
    db_class = ClassService.get_class_by_id(db, class_id, teacher_id)
    if not db_class:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Class not found"
        )
    return db_class


@router.put("/{class_id}", response_model=ClassResponseSchema)
def update_class(
    class_id: int,
    update_data: ClassUpdateSchema,
    teacher_id: int = Depends(get_teacher_id),
    db: Session = Depends(get_db)
):
    """Update a class (teacher only)."""
    db_class = ClassService.update_class(db, class_id, teacher_id, update_data)
    if not db_class:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Class not found"
        )
    return db_class


@router.delete("/{class_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_class(
    class_id: int,
    teacher_id: int = Depends(get_teacher_id),
    db: Session = Depends(get_db)
):
    """Delete a class (teacher only)."""
    success = ClassService.delete_class(db, class_id, teacher_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Class not found"
        )
    return {"message": "Class deleted successfully"}
