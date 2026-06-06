from sqlalchemy import Column, Integer, String, Boolean, DateTime
from sqlalchemy.sql import func

from app.core.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)

    full_name = Column(String(100), nullable=False)

    email = Column(String(120), unique=True, nullable=False, index=True)

    password_hash = Column(String(255), nullable=False)

    role = Column(String(20), default="user")

    avatar = Column(String(255), nullable=True)

    is_active = Column(Boolean, default=True)

    is_activate = Column(Boolean, default=False)

    verify_code = Column(String(4), nullable=True)

    verify_code_expires_at = Column(DateTime(timezone=True), nullable=True)

    verify_code_sent_count = Column(Integer, nullable=False, default=0)

    verify_code_last_sent_at = Column(DateTime(timezone=True), nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )