from email.message import EmailMessage
import smtplib

from fastapi import HTTPException

from app.core.config import settings


def send_verification_email(to_email: str, code: str) -> None:
    if (
        not settings.SMTP_HOST
        or not settings.SMTP_USER
        or not settings.SMTP_PASSWORD
        or not settings.SMTP_FROM_EMAIL
    ):
        raise HTTPException(
            status_code=500,
            detail="SMTP chưa cấu hình. Vui lòng thiết lập SMTP_* trong .env",
        )

    msg = EmailMessage()
    msg["Subject"] = "Ma xac thuc tai khoan TeachWork"
    msg["From"] = settings.SMTP_FROM_EMAIL
    msg["To"] = to_email
    msg.set_content(
        ""
        "Xin chao,\n\n"
        f"Ma xac thuc tai khoan cua ban la: {code}\n"
        "Ma co hieu luc trong 10 phut.\n\n"
        "TeachWork"
    )

    with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT) as server:
        if settings.SMTP_USE_TLS:
            server.starttls()
        server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
        server.send_message(msg)