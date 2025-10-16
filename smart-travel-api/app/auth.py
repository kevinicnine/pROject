from datetime import datetime, timedelta
from jose import jwt
from passlib.hash import bcrypt

SECRET = "change-this-secret"
ALGO = "HS256"
EXPIRE_MIN = 120

def hash_pw(pw: str) -> str:
    return bcrypt.hash(pw)

def verify_pw(pw: str, pw_hash: str) -> bool:
    return bcrypt.verify(pw, pw_hash)

def create_token(sub: str) -> str:
    exp = datetime.utcnow() + timedelta(minutes=EXPIRE_MIN)
    return jwt.encode({"sub": sub, "exp": exp}, SECRET, algorithm=ALGO)
