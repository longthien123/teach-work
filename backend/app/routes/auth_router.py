from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.schemas.auth_schema import RegisterSchema
from app.schemas.auth_schema import LoginScheme
from app.schemas.auth_schema import VerifyEmailSchema
from app.schemas.auth_schema import ResendVerifyCodeSchema

from app.core.database import SessionLocal
from app.services.auth_service import (
    register_user,
    login_user,
    verify_email_code,
    resend_verification_code,
)

router = APIRouter(
    prefix="/auth", 
    tags=["Auth"]
    )

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/register")
def register(data: RegisterSchema, db: Session = Depends(get_db)):
    return register_user(data, db)

@router.post("/login")
def login(data: LoginScheme, db: Session = Depends(get_db)):
    return login_user(data, db)


@router.post("/verify-email")
def verify_email(data: VerifyEmailSchema, db: Session = Depends(get_db)):
    return verify_email_code(data, db)


@router.post("/resend-verification-code")
def resend_code(data: ResendVerifyCodeSchema, db: Session = Depends(get_db)):
    return resend_verification_code(data, db)