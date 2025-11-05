import time
from typing import Optional, Dict
import jwt
from passlib.context import CryptContext
from app.config import settings

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_password(pwd: str) -> str:
    return pwd_context.hash(pwd)

def verify_password(pwd: str, hashed: str) -> bool:
    return pwd_context.verify(pwd, hashed)

def create_access_token(subject: str, expires_minutes: Optional[int] = None, extra_claims: Optional[Dict] = None) -> str:
    exp = int(time.time()) + 60 * (expires_minutes or settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    payload = {"sub": subject, "exp": exp}
    if extra_claims:
        payload.update(extra_claims)
    return jwt.encode(payload, settings.SECRET_KEY, algorithm="HS256")
