from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime, Enum as SQLEnum
from sqlalchemy.sql import func
import enum

from app.core.database import Base


class ProcessStatus(str, enum.Enum):
    PENDING = "pending"
    IN_PROGRESS = "in progress"
    FINISH = "finish"


class Class(Base):
    __tablename__ = "classes"

    id = Column(Integer, primary_key=True, index=True)

    teacher_id = Column(Integer, ForeignKey("teachers.id"), nullable=False, index=True)

    name = Column(String(200), nullable=False)

    subject = Column(String(100), nullable=False)

    tuition_fee = Column(Float, nullable=False)

    sessions_per_week = Column(Integer, nullable=False)

    process = Column(
        SQLEnum(
            ProcessStatus,
            values_callable=lambda enum_cls: [item.value for item in enum_cls],
            name="processstatus",
        ),
        default=ProcessStatus.PENDING,
        nullable=False
    )

    start_time = Column(DateTime(timezone=True), nullable=True)

    schedule = Column(String(500), nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )
