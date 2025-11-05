# app/deps.py
from fastapi import Depends, HTTPException, status, Security
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import jwt
from app.config import settings
from app.services.auth_service import get_user_by_id

security = HTTPBearer()

def get_current_user(
    token: HTTPAuthorizationCredentials = Security(security)  # 👈 Security, not Depends
) -> str:
    try:
        payload = jwt.decode(token.credentials, settings.SECRET_KEY, algorithms=["HS256"])
        user_id: str = payload.get("sub")
        if not user_id:
            raise ValueError("Missing sub")
        return user_id
    except Exception:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")

def get_current_user_with_role(
    token: HTTPAuthorizationCredentials = Security(security)  # 👈 Security, not Depends
) -> dict:
    try:
        payload = jwt.decode(token.credentials, settings.SECRET_KEY, algorithms=["HS256"])
        user_id: str = payload.get("sub")
        role: str = payload.get("role", "user")
        if not user_id:
            raise ValueError("Missing sub")
        user = get_user_by_id(user_id)
        if not user:
            raise ValueError("User not found")
        return {"id": user_id, "role": role}
    except Exception:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")

def require_admin(ident = Depends(get_current_user_with_role)) -> dict:
    if ident["role"] != "admin":
        raise HTTPException(status_code=403, detail="Admin only")
    return ident
