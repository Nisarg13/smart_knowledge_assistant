from fastapi import APIRouter
from app.models.auth import RegisterIn, LoginIn, TokenOut, GoogleOAuthIn, User
from app.services.auth_service import register_user, login_user, verify_google_id_token, authenticate
from app.utils.security import create_access_token
from pydantic import BaseModel, EmailStr

router = APIRouter(prefix="/auth", tags=["auth"])

class RegisterIn(BaseModel):
    email: EmailStr
    password: str
    role: str = "user"  # limit in prod

class LoginIn(BaseModel):
    email: EmailStr
    password: str

class TokenOut(BaseModel):
    access_token: str

@router.post("/register", response_model=User)
def register(body: RegisterIn):
    return register_user(body.email, body.password, role=body.role)

@router.post("/login", response_model=TokenOut)
def login(body: LoginIn):
    token = authenticate(body.email, body.password)
    return TokenOut(access_token=token)


@router.post("/google", response_model=TokenOut)
async def google_login(body: GoogleOAuthIn):
    user = await verify_google_id_token(body.id_token)
    token = create_access_token(user.id)
    return TokenOut(access_token=token)
