from pydantic import BaseModel, EmailStr, field_validator

class RegisterSchema(BaseModel):
    fullname: str
    email: EmailStr
    password: str
    role: str

class LoginScheme(BaseModel):
    email: EmailStr
    password: str


class VerifyEmailSchema(BaseModel):
    email: EmailStr
    code: str

    @field_validator("code")
    @classmethod
    def validate_code(cls, value: str) -> str:
        if len(value) != 4 or not value.isdigit():
            raise ValueError("Code must be exactly 4 digits")
        return value


class ResendVerifyCodeSchema(BaseModel):
    email: EmailStr