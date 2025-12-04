'''
Authentication schemas.
'''
from typing import Optional
from pydantic import BaseModel, EmailStr, Field

from app.models.user import UserRole


class RegisterRequest(BaseModel):
    '''Registration request.'''
    name: str = Field(..., min_length=1, max_length=100)
    email: EmailStr
    password: str = Field(..., min_length=6)
    role: UserRole = UserRole.USER
    merchant_name: Optional[str] = None


class LoginRequest(BaseModel):
    '''Login request.'''
    email: EmailStr
    password: str


class UserInfo(BaseModel):
    '''User info in response.'''
    id: int
    name: str
    email: str
    role: str
    points: int


class LoginResponse(BaseModel):
    '''Login response.'''
    access_token: str
    token_type: str = 'bearer'
    expires_in: int
    user: UserInfo


class TokenResponse(BaseModel):
    '''Token refresh response.'''
    access_token: str
    token_type: str = 'bearer'
    expires_in: int
