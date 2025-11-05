import uuid
from typing import Dict
from fastapi import HTTPException, status
from app.utils.security import hash_password, verify_password, create_access_token
from app.models.auth import User
from app.config import settings
import httpx

_USERS: Dict[str, dict] = {}
_EMAIL_TO_ID: Dict[str, str] = {}

def register_user(email: str, password: str, role: str = "user") -> User:
    if email in _EMAIL_TO_ID:
        raise HTTPException(status_code=400, detail="User already exists")
    uid = str(uuid.uuid4())
    _EMAIL_TO_ID[email] = uid
    _USERS[uid] = {
        "id": uid,
        "email": email,
        "password_hash": hash_password(password),
        "role": role,
    }
    return User(id=uid, email=email, role=role)

def authenticate(email: str, password: str) -> str:
    if email not in _EMAIL_TO_ID:
        raise HTTPException(status_code=400, detail="Invalid credentials")
    uid = _EMAIL_TO_ID[email]
    rec = _USERS[uid]
    if not verify_password(password, rec["password_hash"]):
        raise HTTPException(status_code=400, detail="Invalid credentials")
    return create_access_token(subject=uid, extra_claims={"role": rec["role"]})

def get_user_by_id(user_id: str) -> User | None:
    rec = _USERS.get(user_id)
    if not rec:
        return None
    return User(id=rec["id"], email=rec["email"], role=rec["role"])

def login_user(email: str, password: str) -> str:
    uid = _EMAIL_TO_ID.get(email)
    if not uid:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    user = _USERS[uid]
    if not verify_password(password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    return create_access_token(subject=uid)

async def verify_google_id_token(id_token: str) -> User:
    """
    Verify a Google ID token using Google's tokeninfo endpoint.
    Auto-registers the user if they don't exist yet.
    """
    async with httpx.AsyncClient(timeout=10) as client:
        resp = await client.get("https://oauth2.googleapis.com/tokeninfo", params={"id_token": id_token})
        if resp.status_code != 200:
            raise HTTPException(status_code=401, detail="Invalid Google token")
        data = resp.json()
        aud = data.get("aud")
        email = data.get("email")
        iss = data.get("iss")

        if iss not in {"https://accounts.google.com", "accounts.google.com"}:
            raise HTTPException(status_code=401, detail="Invalid issuer")

        if not email or aud not in settings.google_allowed_audiences:
            raise HTTPException(status_code=401, detail="Invalid Google token audience")
        if email not in _EMAIL_TO_ID:
            # auto-register with a random password
            user = register_user(email=email, password=str(uuid.uuid4()))
            return user
        uid = _EMAIL_TO_ID[email]
        return User(id=uid, email=email)
