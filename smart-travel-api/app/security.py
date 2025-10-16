from datetime import datetime, timedelta
from jose import jwt, JWTError
from passlib.context import CryptContext
from .settings import settings

pwd = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_password(p: str) -> str:
    return pwd.hash(p)

def verify_password(p: str, hp: str) -> bool:
    return pwd.verify(p, hp)

def _make_token(sub: str, minutes: int, typ: str):
    payload = {
        "sub": sub,
        "type": typ,
        "iss": "smart-travel",
        "iat": int(datetime.utcnow().timestamp()),
        "exp": int((datetime.utcnow() + timedelta(minutes=minutes)).timestamp()),
    }
    return jwt.encode(payload, settings.jwt_secret, algorithm=settings.jwt_algo)

def create_access_token(sub: str) -> str:
    return _make_token(sub, settings.access_ttl_min, "access")

def create_refresh_token(sub: str) -> str:
    return _make_token(sub, settings.refresh_ttl_days * 24 * 60, "refresh")

def decode_token(token: str) -> dict:
    return jwt.decode(token, settings.jwt_secret, algorithms=[settings.jwt_algo])
