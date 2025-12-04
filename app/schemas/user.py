'''
User schemas.
'''
from typing import Optional
from pydantic import BaseModel


class UserResponse(BaseModel):
    '''User response.'''
    id: int
    name: str
    email: str
    points: int
    role: str
    created_at: str
    
    class Config:
        from_attributes = True


class UserPointsResponse(BaseModel):
    '''User points response.'''
    user_id: int
    points: int


class TopupRequest(BaseModel):
    '''Topup request.'''
    amount: int


class TopupResponse(BaseModel):
    '''Topup response.'''
    id: int
    user_id: int
    amount: int
    new_balance: int
    created_at: str


class PointLogResponse(BaseModel):
    '''Point log response.'''
    id: int
    type: str
    points: int
    reason: str
    description: Optional[str]
    created_at: str
