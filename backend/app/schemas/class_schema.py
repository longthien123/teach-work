from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from enum import Enum


class ProcessStatus(str, Enum):
    PENDING = "pending"
    IN_PROGRESS = "in progress"
    FINISH = "finish"


class ClassCreateSchema(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    subject: str = Field(..., min_length=1, max_length=100)
    tuition_fee: float = Field(..., gt=0)
    sessions_per_week: int = Field(..., ge=1)
    start_time: Optional[datetime] = None
    schedule: Optional[str] = Field(None, max_length=500)


class ClassUpdateSchema(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=200)
    subject: Optional[str] = Field(None, min_length=1, max_length=100)
    tuition_fee: Optional[float] = Field(None, gt=0)
    sessions_per_week: Optional[int] = Field(None, ge=1)
    process: Optional[ProcessStatus] = None
    start_time: Optional[datetime] = None
    schedule: Optional[str] = Field(None, max_length=500)


class ClassResponseSchema(BaseModel):
    id: int
    teacher_id: int
    name: str
    subject: str
    tuition_fee: float
    sessions_per_week: int
    process: ProcessStatus
    start_time: Optional[datetime]
    schedule: Optional[str]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
