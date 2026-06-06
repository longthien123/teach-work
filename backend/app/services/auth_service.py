from fastapi import HTTPException
from sqlalchemy.orm import Session
from datetime import datetime, timedelta, timezone
import random

from app.models.user_model import User
from app.models.teacher_model import Teacher
from app.models.student_model import Student

from app.services.password_service import hash_password, verify_password
from app.core.security import create_access_token
from app.services.mail_service import send_verification_email

VERIFY_CODE_TTL_MINUTES = 10
RESEND_COOLDOWN_SECONDS = 60
MAX_RESEND_PER_DAY = 5


def _generate_verify_code() -> str:
    return f"{random.randint(0, 9999):04d}"


def _as_utc(dt: datetime | None) -> datetime | None:
    if dt is None:
        return None
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def _can_resend(user: User, now: datetime) -> None:
    last_sent_at = _as_utc(user.verify_code_last_sent_at)
    if last_sent_at:
        seconds_since_last = (now - last_sent_at).total_seconds()
        if seconds_since_last < RESEND_COOLDOWN_SECONDS:
            wait_seconds = int(RESEND_COOLDOWN_SECONDS - seconds_since_last)
            raise HTTPException(
                429,
                f"Vui lòng chờ {wait_seconds} giây trước khi gửi lại mã",
            )

        # Reset counter when date changes in UTC.
        if last_sent_at.date() != now.date():
            user.verify_code_sent_count = 0

    if user.verify_code_sent_count >= MAX_RESEND_PER_DAY:
        raise HTTPException(429, "Bạn đã vượt quá số lần gửi mã trong hôm nay")

def register_user(data, db : Session):

    old_user = db.query(User).filter(
        User.email == data.email
        ).first()

    if old_user:
        raise HTTPException(400, "Email đã tồn tại")
    
    verify_code = _generate_verify_code()
    now = datetime.now(timezone.utc)
    verify_code_expires_at = now + timedelta(minutes=VERIFY_CODE_TTL_MINUTES)

    user = User(
        full_name = data.fullname,
        email = data.email,
        password_hash = hash_password(data.password),
        role = data.role,
        is_activate = False,
        verify_code = verify_code,
        verify_code_expires_at = verify_code_expires_at,
        verify_code_sent_count = 1,
        verify_code_last_sent_at = now,
    )

    try:
        db.add(user)
        db.flush()

        if data.role == "teacher":
            db.add(Teacher(user_id = user.id))
        elif data.role == "student":
            db.add(Student(user_id = user.id))

        send_verification_email(user.email, verify_code)

        db.commit()
        db.refresh(user)
    except Exception:
        db.rollback()
        raise

    return {
        "message": "Đăng ký thành công, vui lòng kiểm tra email để lấy mã xác thực 4 số",
        "is_activate": user.is_activate,
    }

def login_user(data, db : Session):

    user = db.query(User).filter(
        User.email == data.email
    ).first()

    if not user:
        raise HTTPException(400, "Email không tồn tại")
    
    if not verify_password(data.password, user.password_hash):
        raise HTTPException(400, "Mật khẩu không đúng")

    if not user.is_activate:
        raise HTTPException(403, "Tài khoản chưa được kích hoạt")
    
    token = create_access_token({
        "user_id": user.id,
        "email": user.email,
        "role": user.role,
        "sub": user.email,
    })

    return {
        "access_token": token,
        "token_type": "bearer",
        "role": user.role
    }


def verify_email_code(data, db: Session):
    user = db.query(User).filter(User.email == data.email).first()

    if not user:
        raise HTTPException(400, "Email không tồn tại")

    if user.is_activate:
        return {"message": "Tài khoản đã được kích hoạt", "is_activate": True}

    if not user.verify_code or not user.verify_code_expires_at:
        raise HTTPException(400, "Mã xác thực không hợp lệ")

    now = datetime.now(timezone.utc)
    expires_at = _as_utc(user.verify_code_expires_at)

    if expires_at is None or now > expires_at:
        raise HTTPException(400, "Mã xác thực đã hết hạn")

    if data.code != user.verify_code:
        raise HTTPException(400, "Mã xác thực không đúng")

    user.is_activate = True
    user.verify_code = None
    user.verify_code_expires_at = None
    user.verify_code_sent_count = 0
    user.verify_code_last_sent_at = None
    db.commit()

    return {"message": "Xác thực tài khoản thành công", "is_activate": True}


def resend_verification_code(data, db: Session):
    user = db.query(User).filter(User.email == data.email).first()

    if not user:
        raise HTTPException(400, "Email không tồn tại")

    if user.is_activate:
        return {"message": "Tài khoản đã được kích hoạt", "is_activate": True}

    now = datetime.now(timezone.utc)
    _can_resend(user, now)

    new_code = _generate_verify_code()
    user.verify_code = new_code
    user.verify_code_expires_at = now + timedelta(minutes=VERIFY_CODE_TTL_MINUTES)
    user.verify_code_last_sent_at = now
    user.verify_code_sent_count += 1

    try:
        send_verification_email(user.email, new_code)
        db.commit()
    except Exception:
        db.rollback()
        raise

    return {
        "message": "Đã gửi lại mã xác thực 4 số qua email",
        "is_activate": False,
        "remaining_today": MAX_RESEND_PER_DAY - user.verify_code_sent_count,
    }