from sqlalchemy import Column, Integer, String, ForeignKey
from app.core.database import Base


class Student(Base):
    __tablename__ = "students"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(Integer, ForeignKey("users.id"), unique=True)

    level = Column(String(50), default="beginner")

    learning_goal = Column(String(255))