from sqlalchemy import Column, Integer, String, ForeignKey
from app.core.database import Base


class Teacher(Base):
    __tablename__ = "teachers"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(Integer, ForeignKey("users.id"), unique=True)

    bio = Column(String(500))

    expertise = Column(String(200))

    experience_years = Column(Integer, default=0)