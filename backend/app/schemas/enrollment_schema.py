from pydantic import BaseModel


class EnrollSchema(BaseModel):
    student_id: int


class EnrollResponseSchema(BaseModel):
    id: int
    class_id: int
    student_id: int

    class Config:
        from_attributes = True
