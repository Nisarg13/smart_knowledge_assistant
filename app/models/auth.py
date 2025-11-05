from pydantic import BaseModel, EmailStr, Field
from typing import Literal

class RegisterIn(BaseModel):
    email: EmailStr
    password: str = Field(min_length=6)

class LoginIn(BaseModel):
    email: EmailStr
    password: str

class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"

class GoogleOAuthIn(BaseModel):
    id_token: str

class User(BaseModel):
    id: str
    email: EmailStr
    role: Literal["admin", "user"] = "user"