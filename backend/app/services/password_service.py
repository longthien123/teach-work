from passlib.context import CryptContext

pwd_context = CryptContext(
    # Argon2 is used for new hashes, bcrypt is kept for backward compatibility.
    schemes=["argon2", "bcrypt"],
    deprecated="auto",
)

def hash_password(password):
    return pwd_context.hash(password)

def verify_password(plain, hashed):
    return pwd_context.verify(plain, hashed)