from sqlalchemy import Column, Integer, ForeignKey, DateTime
from sqlalchemy.sql import func

from app.core.database import Base


class Enrollment(Base):
    __tablename__ = "enrollments"

    id = Column(Integer, primary_key=True, index=True)

    class_id = Column(Integer, ForeignKey("classes.id"), nullable=False, index=True)

    student_id = Column(Integer, ForeignKey("students.id"), nullable=False, index=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
